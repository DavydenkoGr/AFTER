import json
from pathlib import Path
import fitz  # PyMuPDF
from pptx import Presentation
from pptx.util import Pt

# Determine paths relative to script location
script_dir = Path(__file__).resolve().parent
data_dir = script_dir / 'environment' / 'data'

# Read sensitive strings from reference file
with open(data_dir / 'sensitive_strings.json', 'r') as f:
    sensitive_data = json.load(f)
    sensitive_strings = sensitive_data['sensitive_strings']

# Initialize report
report = {
    'sensitive_strings': sensitive_strings,
    'pdf_redactions': {},
    'pptx_replacements': {},
    'validation': {}
}

# ============================================================================
# PART 1: Redact PDF using PyMuPDF (fitz)
# ============================================================================

pdf_input = data_dir / 'sensitive.pdf'
pdf_output = Path('redacted.pdf')

# Open PDF
doc = fitz.open(str(pdf_input))

# For each sensitive string, search and redact
for needle in sensitive_strings:
    redaction_count = 0
    for page in doc:
        # Search for all occurrences of the needle
        rects = page.search_for(needle)
        for rect in rects:
            # Add redaction annotation (black fill)
            page.add_redact_annot(rect, fill=(0, 0, 0))
            redaction_count += 1
    report['pdf_redactions'][needle] = redaction_count

# Apply redactions to all pages (this removes underlying glyphs)
for page in doc:
    page.apply_redactions()

# Strip metadata to remove author/affiliation info
doc.set_metadata({})

# Save redacted PDF
doc.save(str(pdf_output), garbage=4, deflate=True)
doc.close()

# ============================================================================
# PART 2: Update PPTX using python-pptx
# ============================================================================

pptx_input = data_dir / 'presentation.pptx'
pptx_output = Path('updated.pptx')

# Open presentation
prs = Presentation(str(pptx_input))

# Process all slides
for slide in prs.slides:
    # Process all shapes with text
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue

        # Process text frame paragraphs
        for para in shape.text_frame.paragraphs:
            for run in para.runs:
                for needle in sensitive_strings:
                    if needle in run.text:
                        # Count replacements
                        count = run.text.count(needle)
                        report['pptx_replacements'][needle] = \
                            report['pptx_replacements'].get(needle, 0) + count
                        # Replace text while preserving run formatting
                        run.text = run.text.replace(needle, '[REDACTED]')

    # Process speaker notes
    if slide.has_notes_slide:
        notes_frame = slide.notes_slide.notes_text_frame
        for para in notes_frame.paragraphs:
            for run in para.runs:
                for needle in sensitive_strings:
                    if needle in run.text:
                        # Count replacements
                        count = run.text.count(needle)
                        report['pptx_replacements'][needle] = \
                            report['pptx_replacements'].get(needle, 0) + count
                        # Replace text
                        run.text = run.text.replace(needle, '[REDACTED]')

# Save updated presentation
prs.save(str(pptx_output))

# ============================================================================
# PART 3: Validation - re-extract and confirm redaction
# ============================================================================

# Validate PDF redaction
pdf_validation = {'redacted_strings_found': []}
doc_check = fitz.open(str(pdf_output))
for page in doc_check:
    extracted_text = page.get_text()
    for needle in sensitive_strings:
        if needle in extracted_text:
            pdf_validation['redacted_strings_found'].append(needle)
doc_check.close()

if not pdf_validation['redacted_strings_found']:
    pdf_validation['status'] = 'PASS: All sensitive strings removed from PDF'
else:
    pdf_validation['status'] = 'FAIL: Some sensitive strings still present in PDF'

report['validation']['pdf'] = pdf_validation

# Validate PPTX replacement
pptx_validation = {'redacted_strings_found': []}
prs_check = Presentation(str(pptx_output))
for slide in prs_check.slides:
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        slide_text = shape.text
        for needle in sensitive_strings:
            if needle in slide_text:
                pptx_validation['redacted_strings_found'].append(needle)

    if slide.has_notes_slide:
        notes_text = slide.notes_slide.notes_text_frame.text
        for needle in sensitive_strings:
            if needle in notes_text:
                pptx_validation['redacted_strings_found'].append(needle)

if not pptx_validation['redacted_strings_found']:
    pptx_validation['status'] = 'PASS: All sensitive strings replaced in PPTX'
else:
    pptx_validation['status'] = 'FAIL: Some sensitive strings still present in PPTX'

report['validation']['pptx'] = pptx_validation

# ============================================================================
# PART 4: Write report
# ============================================================================

with open('redaction_report.json', 'w') as f:
    json.dump(report, f, indent=2)

print("Redaction and replacement complete.")
print(f"PDF redactions: {report['pdf_redactions']}")
print(f"PPTX replacements: {report['pptx_replacements']}")
print(f"Validation: {report['validation']}")
