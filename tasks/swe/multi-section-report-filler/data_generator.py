#!/usr/bin/env python3
"""Generate template.docx with 3 sections, each having distinct header/footer placeholders."""
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

def add_section_break(doc):
    """Add a continuous/next-page section break to create a new section."""
    paragraph = doc.add_paragraph()
    pPr = paragraph._p.get_or_add_pPr()
    sectPr = OxmlElement('w:sectPr')
    pPr.append(sectPr)
    return paragraph

def set_header_text(section, text):
    """Set the header text for a section."""
    header = section.header
    header.is_linked_to_previous = False
    # Clear existing paragraphs and set text
    for para in header.paragraphs:
        for run in para.runs:
            run.text = ''
        if para.runs:
            para.runs[0].text = text
        else:
            para.add_run(text)
        break  # Only set first paragraph

def set_footer_text(section, text):
    """Set the footer text for a section."""
    footer = section.footer
    footer.is_linked_to_previous = False
    for para in footer.paragraphs:
        for run in para.runs:
            run.text = ''
        if para.runs:
            para.runs[0].text = text
        else:
            para.add_run(text)
        break

doc = Document()

# Add body paragraphs for 3 sections with section breaks
doc.add_paragraph("This is the body of section one.")

# Section break to create section 2
p1 = doc.add_paragraph()
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
pPr1 = p1._p.get_or_add_pPr()
sectPr1 = OxmlElement('w:sectPr')
pPr1.append(sectPr1)

doc.add_paragraph("This is the body of section two.")

# Section break to create section 3
p2 = doc.add_paragraph()
pPr2 = p2._p.get_or_add_pPr()
sectPr2 = OxmlElement('w:sectPr')
pPr2.append(sectPr2)

doc.add_paragraph("This is the body of section three.")

# Save first to establish sections, then reload and set headers/footers
temp_path = _ENV_DATA / 'template.docx'
doc.save(str(temp_path))

# Reload and set headers/footers per section
doc2 = Document(str(temp_path))

header_template = '{{SECTION_TITLE}} - {{DEPT}}'
footer_template = 'Author: {{PAGE_AUTHOR}}'

for i, section in enumerate(doc2.sections):
    # Set header
    header = section.header
    header.is_linked_to_previous = False
    paras = header.paragraphs
    if paras:
        p = paras[0]
        # Remove all runs
        for run in p.runs:
            run._r.getparent().remove(run._r)
        p.add_run(header_template)
    else:
        header.add_paragraph(header_template)

    # Set footer
    footer = section.footer
    footer.is_linked_to_previous = False
    fparas = footer.paragraphs
    if fparas:
        fp = fparas[0]
        for run in fp.runs:
            run._r.getparent().remove(run._r)
        fp.add_run(footer_template)
    else:
        footer.add_paragraph(footer_template)

doc2.save(str(temp_path))

# Verify
doc3 = Document(str(temp_path))
print(f"Number of sections: {len(doc3.sections)}")
for i, section in enumerate(doc3.sections):
    h_text = ' '.join(p.text for p in section.header.paragraphs)
    f_text = ' '.join(p.text for p in section.footer.paragraphs)
    print(f"Section {i+1} header: '{h_text}'")
    print(f"Section {i+1} footer: '{f_text}'")

print(f"Created: {temp_path}")
