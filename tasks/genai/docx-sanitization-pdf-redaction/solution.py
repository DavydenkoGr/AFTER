import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'environment' / 'data'
OUTPUT = ROOT / 'output'
OUTPUT.mkdir(parents=True, exist_ok=True)

# ── Load sensitive values ──────────────────────────────────────────────────
with open(DATA / 'sensitive_values.json') as f:
    sensitive = json.load(f)

FULL_NAME   = sensitive['FULL_NAME']
SSN         = sensitive['SSN']
ACCOUNT_NO  = sensitive['ACCOUNT_NO']

PLACEHOLDERS = {
    'FULL_NAME':   FULL_NAME,
    'SSN':         SSN,
    'ACCOUNT_NO':  ACCOUNT_NO,
}

REDACTED = '[REDACTED]'

# ══════════════════════════════════════════════════════════════════════════
# DOCX SANITIZATION
# ══════════════════════════════════════════════════════════════════════════
from docx import Document

def replace_in_paragraph(para, replacements: dict) -> int:
    """Replace keys with values in paragraph, handling split runs.
    Returns number of replacements made."""
    full_text = para.text
    changed = False
    new_text = full_text
    for placeholder, value in replacements.items():
        if placeholder in new_text:
            new_text = new_text.replace(placeholder, value)
            changed = True
    if changed and para.runs:
        para.runs[0].text = new_text
        for run in para.runs[1:]:
            run.text = ''
        return 1
    return 0

def process_table(table, replacements):
    count = 0
    for row in table.rows:
        for cell in row.cells:
            for para in cell.paragraphs:
                count += replace_in_paragraph(para, replacements)
            for nested in cell.tables:
                count += process_table(nested, replacements)
    return count

def apply_replacements(doc, replacements):
    count = 0
    for para in doc.paragraphs:
        count += replace_in_paragraph(para, replacements)
    for table in doc.tables:
        count += process_table(table, replacements)
    for section in doc.sections:
        for para in section.header.paragraphs:
            count += replace_in_paragraph(para, replacements)
        for para in section.footer.paragraphs:
            count += replace_in_paragraph(para, replacements)
    return count

doc = Document(DATA / 'sensitive_template.docx')

# Pass 1: replace {{PLACEHOLDER}} markers with real values
pass1_map = {'{{' + k + '}}': v for k, v in PLACEHOLDERS.items()}
apply_replacements(doc, pass1_map)

# Pass 2: replace real sensitive values with [REDACTED]
pass2_map = {v: REDACTED for v in PLACEHOLDERS.values()}
apply_replacements(doc, pass2_map)

doc.save(str(OUTPUT / 'sanitized.docx'))
print('Saved sanitized.docx')

# ── Verify DOCX ────────────────────────────────────────────────────────────
def collect_all_text(doc):
    texts = []
    for para in doc.paragraphs:
        texts.append(para.text)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    texts.append(para.text)
    for section in doc.sections:
        for para in section.header.paragraphs:
            texts.append(para.text)
        for para in section.footer.paragraphs:
            texts.append(para.text)
    return texts

verify_doc = Document(str(OUTPUT / 'sanitized.docx'))
all_texts = collect_all_text(verify_doc)
combined = ' '.join(all_texts)

docx_clean = True
for val in PLACEHOLDERS.values():
    if val in combined:
        docx_clean = False
for key in PLACEHOLDERS:
    if '{{' + key + '}}' in combined:
        docx_clean = False

docx_redacted_count = combined.count(REDACTED)

# ══════════════════════════════════════════════════════════════════════════
# PDF REDACTION
# ══════════════════════════════════════════════════════════════════════════
import fitz  # PyMuPDF

pdf_doc = fitz.open(str(DATA / 'sensitive_report.pdf'))

needles = [FULL_NAME, SSN, ACCOUNT_NO]

for page in pdf_doc:
    for needle in needles:
        hits = page.search_for(needle)
        for rect in hits:
            page.add_redact_annot(rect, fill=(0, 0, 0))
    page.apply_redactions()

# Strip metadata
pdf_doc.set_metadata({})

pdf_doc.save(str(OUTPUT / 'redacted.pdf'), garbage=4, deflate=True)
pdf_doc.close()
print('Saved redacted.pdf')

# ── Verify PDF ─────────────────────────────────────────────────────────────
verify_pdf = fitz.open(str(OUTPUT / 'redacted.pdf'))
pdf_pages = len(verify_pdf)
pdf_text = ''
for page in verify_pdf:
    pdf_text += page.get_text()
verify_pdf.close()

pdf_clean = True
for needle in needles:
    if needle in pdf_text:
        pdf_clean = False

# ══════════════════════════════════════════════════════════════════════════
# PPTX SUMMARY REPORT
# ══════════════════════════════════════════════════════════════════════════
from pptx import Presentation
from pptx.util import Inches, Pt

prs = Presentation()

# Helper: set text at run level (preserves formatting, clears extra runs)
def set_paragraph_text_run_level(para, text):
    """Set paragraph text by editing runs, not shape.text."""
    if para.runs:
        para.runs[0].text = text
        for run in para.runs[1:]:
            run.text = ''
    else:
        para.add_run().text = text

# ── Slide 1: Title slide ───────────────────────────────────────────────────
slide_layout = prs.slide_layouts[0]  # Title Slide layout
slide1 = prs.slides.add_slide(slide_layout)

# Set title via run-level editing
title_tf = slide1.shapes.title.text_frame
for para in title_tf.paragraphs:
    set_paragraph_text_run_level(para, '')
set_paragraph_text_run_level(title_tf.paragraphs[0], 'Redaction Pipeline Summary')

# Set subtitle via run-level editing
subtitle_ph = slide1.placeholders[1]
subtitle_tf = subtitle_ph.text_frame
for para in subtitle_tf.paragraphs:
    set_paragraph_text_run_level(para, '')
set_paragraph_text_run_level(subtitle_tf.paragraphs[0], 'Automated Sensitive Data Removal Report')

# ── Slide 2: DOCX Results ─────────────────────────────────────────────────
slide_layout2 = prs.slide_layouts[1]  # Title and Content layout
slide2 = prs.slides.add_slide(slide_layout2)

title2_tf = slide2.shapes.title.text_frame
for para in title2_tf.paragraphs:
    set_paragraph_text_run_level(para, '')
set_paragraph_text_run_level(title2_tf.paragraphs[0], 'DOCX Sanitization Results')

# Body content
body2_ph = slide2.placeholders[1]
body2_tf = body2_ph.text_frame
body2_tf.clear()

# Bullet 1: Status
docx_status = 'Status: CLEAN' if docx_clean else 'Status: FAILED'
p_status = body2_tf.paragraphs[0]
set_paragraph_text_run_level(p_status, docx_status)

# Bullet 2: Redacted count
p_count = body2_tf.add_paragraph()
set_paragraph_text_run_level(p_count, f'Redacted occurrences: {docx_redacted_count}')

# Bullet 3: Fields redacted
p_fields = body2_tf.add_paragraph()
set_paragraph_text_run_level(p_fields, f'Sensitive fields processed: {len(PLACEHOLDERS)}')

# ── Slide 3: PDF Results ──────────────────────────────────────────────────
slide_layout3 = prs.slide_layouts[1]  # Title and Content layout
slide3 = prs.slides.add_slide(slide_layout3)

title3_tf = slide3.shapes.title.text_frame
for para in title3_tf.paragraphs:
    set_paragraph_text_run_level(para, '')
set_paragraph_text_run_level(title3_tf.paragraphs[0], 'PDF Redaction Results')

# Body content
body3_ph = slide3.placeholders[1]
body3_tf = body3_ph.text_frame
body3_tf.clear()

# Bullet 1: Status
pdf_status = 'Status: CLEAN' if pdf_clean else 'Status: FAILED'
p_pdf_status = body3_tf.paragraphs[0]
set_paragraph_text_run_level(p_pdf_status, pdf_status)

# Bullet 2: Pages processed
p_pages = body3_tf.add_paragraph()
set_paragraph_text_run_level(p_pages, f'Pages processed: {pdf_pages}')

# Bullet 3: Strings redacted
p_strings = body3_tf.add_paragraph()
set_paragraph_text_run_level(p_strings, f'Sensitive strings removed: {len(needles)}')

prs.save(str(OUTPUT / 'redaction_summary.pptx'))
print('Saved redaction_summary.pptx')

# ══════════════════════════════════════════════════════════════════════════
# Write verification report
# ══════════════════════════════════════════════════════════════════════════
report = {
    'docx_clean': docx_clean,
    'pdf_clean': pdf_clean,
    'docx_redacted_count': docx_redacted_count,
    'pdf_pages': pdf_pages,
}

with open(str(OUTPUT / 'verification_report.json'), 'w') as f:
    json.dump(report, f, indent=2)
print('Saved verification_report.json')
print(json.dumps(report, indent=2))
