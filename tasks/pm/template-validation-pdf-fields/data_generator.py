#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

#!/usr/bin/env python3
import json
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, ArrayObject, NameObject, TextStringObject, NumberObject

# Create data directory
data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

# Create a Word template with various placeholder types
doc = Document()

# Add title
title = doc.add_paragraph('Employee Onboarding Form')
title.style = 'Heading 1'

# Add paragraphs with placeholders
doc.add_paragraph('Employee Name: {{CANDIDATE_NAME}}')
doc.add_paragraph('Department: {{DEPARTMENT}}')
doc.add_paragraph('Start Date: {{START_DATE}}')

# Add a table with placeholders
table = doc.add_table(rows=3, cols=2)
table.style = 'Light Grid Accent 1'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Field'
hdr_cells[1].text = 'Value'

table.rows[1].cells[0].text = 'Manager'
table.rows[1].cells[1].text = '{{MANAGER_NAME}}'

table.rows[2].cells[0].text = 'I agree to terms'
table.rows[2].cells[1].text = '{{AGREE_CHECKBOX}}'

# Add a section with header/footer
section = doc.sections[0]
header_para = section.header.paragraphs[0]
header_para.text = 'Template ID: {{TEMPLATE_ID}}'

footer_para = section.footer.paragraphs[0]
footer_para.text = 'Approved by: {{APPROVED_BY_CHECKBOX}}'

# Add nested table
nested_table = doc.add_table(rows=2, cols=2)
nested_table.rows[0].cells[0].text = 'Skill'
nested_table.rows[0].cells[1].text = 'Level'
nested_table.rows[1].cells[0].text = 'Python'
nested_table.rows[1].cells[1].text = '{{SKILL_LEVEL}}'

# Save docx
doc.save(data_dir / 'template.docx')
print(f"Created {data_dir / 'template.docx'}")

# Create a PDF form with AcroForm fields
writer = PdfWriter()
writer.add_blank_page(width=612, height=792)

# Add AcroForm fields
fields = {
    'candidate_name': {'type': '/Tx', 'value': ''},  # Text field
    'department': {'type': '/Tx', 'value': ''},  # Text field
    'start_date': {'type': '/Tx', 'value': ''},  # Text field
    'manager_name': {'type': '/Tx', 'value': ''},  # Text field
    'agree_checkbox': {'type': '/Btn', 'value': 'Off'},  # Checkbox
    'template_id': {'type': '/Tx', 'value': ''},  # Text field
    'approved_by_checkbox': {'type': '/Btn', 'value': 'Off'},  # Checkbox
    'skill_level': {'type': '/Tx', 'value': ''},  # Text field
    'unused_field': {'type': '/Tx', 'value': ''},  # Orphaned field
}

# Build AcroForm structure
acroform = DictionaryObject()
acroform[NameObject('/SigFlags')] = NumberObject(0)
acroform[NameObject('/Fields')] = ArrayObject()
page = writer.pages[0]
page[NameObject('/Annots')] = ArrayObject()

for idx, (field_name, field_info) in enumerate(fields.items()):
    field_dict = DictionaryObject()
    field_dict[NameObject('/Type')] = NameObject('/Annot')
    field_dict[NameObject('/Subtype')] = NameObject('/Widget')
    field_dict[NameObject('/T')] = TextStringObject(field_name)
    field_dict[NameObject('/FT')] = NameObject(field_info['type'])
    field_dict[NameObject('/V')] = TextStringObject(field_info['value'])
    field_dict[NameObject('/Rect')] = ArrayObject([NumberObject(100), NumberObject(700 - idx * 30), NumberObject(400), NumberObject(720 - idx * 30)])
    field_dict[NameObject('/P')] = page.indirect_reference

    field_ref = writer._add_object(field_dict)
    acroform[NameObject('/Fields')].append(field_ref)
    page[NameObject('/Annots')].append(field_ref)

writer._root_object[NameObject('/AcroForm')] = acroform

# Save PDF
pdf_path = data_dir / 'form_template.pdf'
with open(pdf_path, 'wb') as f:
    writer.write(f)
print(f"Created {pdf_path}")

print("Data generation complete.")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
