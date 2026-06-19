#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

import json
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import reportlab.lib.pagesizes as pagesizes
from reportlab.pdfgen import canvas

Path('environment/data').mkdir(parents=True, exist_ok=True)

# --- Sensitive values ---
sensitive = {
    "FULL_NAME": "Jonathan Harrington",
    "SSN": "987-65-4321",
    "ACCOUNT_NO": "ACC-2024-789456"
}

with open('environment/data/sensitive_values.json', 'w') as f:
    json.dump(sensitive, f, indent=2)
print('Created environment/data/sensitive_values.json')

# --- Create DOCX with split-run placeholders ---
# We directly manipulate XML to create split runs

doc = Document()

def add_split_run_paragraph(para, parts):
    """Add a paragraph with text split across multiple runs."""
    # Clear any default run
    for child in list(para._p):
        if child.tag == qn('w:r'):
            para._p.remove(child)
    for part in parts:
        run_elem = OxmlElement('w:r')
        rpr = OxmlElement('w:rPr')
        run_elem.append(rpr)
        t_elem = OxmlElement('w:t')
        t_elem.text = part
        t_elem.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        run_elem.append(t_elem)
        para._p.append(run_elem)

# Title paragraph (normal, not split)
doc.add_heading('Confidential Employee Record', level=1)

# Paragraph with split {{FULL_NAME}}
p1 = doc.add_paragraph()
add_split_run_paragraph(p1, ['Employee Name: {{FULL', '_NAME}}'])

# Paragraph with split {{SSN}}
p2 = doc.add_paragraph()
add_split_run_paragraph(p2, ['Social Security Number: {{S', 'S', 'N}}'])

# Paragraph with split {{ACCOUNT_NO}}
p3 = doc.add_paragraph()
add_split_run_paragraph(p3, ['Account Number: {{ACCOUNT', '_NO}}'])

# Normal paragraph
doc.add_paragraph('This document is strictly confidential.')

# Table with placeholders
table = doc.add_table(rows=2, cols=2)
table.style = 'Table Grid'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Field'
hdr_cells[1].text = 'Value'

row1 = table.rows[1].cells
row1[0].text = 'Full Name'
# Split placeholder in table cell
p_cell = row1[1].paragraphs[0]
add_split_run_paragraph(p_cell, ['{{FULL', '_NAME}}'])

# Add a second table row for SSN
row2 = table.add_row().cells
row2[0].text = 'SSN'
p_cell2 = row2[1].paragraphs[0]
add_split_run_paragraph(p_cell2, ['{{S', 'SN}}'])

# Header with placeholder
section = doc.sections[0]
header = section.header
hp = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
add_split_run_paragraph(hp, ['CONFIDENTIAL - ', '{{FULL', '_NAME}}', ' - INTERNAL USE ONLY'])

# Footer with placeholder
footer = section.footer
fp = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
add_split_run_paragraph(fp, ['Account: {{ACCOUNT', '_NO}}'])

doc.save('environment/data/sensitive_template.docx')
print('Created environment/data/sensitive_template.docx')

# --- Create PDF with sensitive strings ---
pdf_path = 'environment/data/sensitive_report.pdf'
c = canvas.Canvas(pdf_path, pagesize=pagesizes.LETTER)
width, height = pagesizes.LETTER

c.setFont('Helvetica-Bold', 16)
c.drawString(72, height - 72, 'Sensitive Personnel Report')

c.setFont('Helvetica', 12)
y = height - 120

lines = [
    f'This report concerns {sensitive["FULL_NAME"]}, an employee of record.',
    f'Their Social Security Number on file is {sensitive["SSN"]}.',
    f'The associated account number is {sensitive["ACCOUNT_NO"]}.',
    '',
    f'Please note that {sensitive["FULL_NAME"]} has requested data review.',
    f'Reference SSN {sensitive["SSN"]} for all correspondence.',
    f'Account {sensitive["ACCOUNT_NO"]} will be closed upon request.',
    '',
    'All information above is strictly confidential.',
    'Unauthorized disclosure is prohibited by law.',
]

for line in lines:
    c.drawString(72, y, line)
    y -= 20

c.showPage()

# Second page
c.setFont('Helvetica', 12)
y2 = height - 72
c.drawString(72, y2, f'Secondary verification for {sensitive["FULL_NAME"]}:')
y2 -= 20
c.drawString(72, y2, f'SSN: {sensitive["SSN"]}')
y2 -= 20
c.drawString(72, y2, f'Account: {sensitive["ACCOUNT_NO"]}')
c.showPage()

c.save()
print(f'Created {pdf_path}')
print('Data generation complete.')


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
