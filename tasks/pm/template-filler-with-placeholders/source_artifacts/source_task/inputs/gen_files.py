#!/usr/bin/env python3
"""Generate template.docx and data.json for the robust template filler task."""

import json
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy


def split_run_text(paragraph, full_text, splits):
    """
    Add a paragraph with text split across multiple runs at the given split points.
    splits is a list of indices where the text is cut.
    E.g., full_text='Hello World', splits=[5] -> runs: 'Hello', ' World'
    """
    # Clear existing runs
    for run in paragraph.runs:
        run.text = ''

    # Remove all existing runs from paragraph XML
    p = paragraph._p
    for r in p.findall(qn('w:r')):
        p.remove(r)

    # Create runs with split text
    positions = [0] + splits + [len(full_text)]
    for i in range(len(positions) - 1):
        chunk = full_text[positions[i]:positions[i+1]]
        run = paragraph.add_run(chunk)


def add_split_paragraph(doc, full_text, splits):
    """Add a paragraph to doc with text split across runs."""
    para = doc.add_paragraph()
    split_run_text(para, full_text, splits)
    return para


def set_header_split(section, full_text, splits):
    """Set header text split across runs."""
    header = section.header
    # Clear existing paragraphs
    for para in header.paragraphs:
        p = para._p
        for r in p.findall(qn('w:r')):
            p.remove(r)
        # Add split runs to first paragraph
        positions = [0] + splits + [len(full_text)]
        for i in range(len(positions) - 1):
            chunk = full_text[positions[i]:positions[i+1]]
            para.add_run(chunk)
        break  # Only modify first paragraph


def set_footer_split(section, full_text, splits):
    """Set footer text split across runs."""
    footer = section.footer
    for para in footer.paragraphs:
        p = para._p
        for r in p.findall(qn('w:r')):
            p.remove(r)
        positions = [0] + splits + [len(full_text)]
        for i in range(len(positions) - 1):
            chunk = full_text[positions[i]:positions[i+1]]
            para.add_run(chunk)
        break


def create_template():
    doc = Document()

    # --- Body paragraphs with split placeholders ---

    # Paragraph 1: FIRST_NAME split after {{ and after FIRST_
    # Full text: "Dear {{FIRST_NAME}} {{LAST_NAME}},"
    # Split {{FIRST_NAME}} at positions: after 'Dear {{', after 'FIRST_', after 'NAME}}'
    # and {{LAST_NAME}} split too
    full1 = "Dear {{FIRST_NAME}} {{LAST_NAME}},"
    # Split: 'Dear {{', 'FIRST_', 'NAME}} {{', 'LAST_', 'NAME}},'
    para1 = doc.add_paragraph()
    p1 = para1._p
    for r in p1.findall(qn('w:r')):
        p1.remove(r)
    chunks1 = ["Dear {{", "FIRST_", "NAME}} {{", "LAST_", "NAME}},"]
    for chunk in chunks1:
        para1.add_run(chunk)

    # Paragraph 2: DATE split
    # Full text: "Date: {{DATE}}"
    para2 = doc.add_paragraph()
    p2 = para2._p
    for r in p2.findall(qn('w:r')):
        p2.remove(r)
    chunks2 = ["Date: {{", "DA", "TE}}"]
    for chunk in chunks2:
        para2.add_run(chunk)

    # Paragraph 3: POSITION split
    # Full text: "Position: {{POSITION}} at {{COMPANY}}"
    para3 = doc.add_paragraph()
    p3 = para3._p
    for r in p3.findall(qn('w:r')):
        p3.remove(r)
    chunks3 = ["Position: {{", "POSIT", "ION}} at {{", "COMP", "ANY}}"]
    for chunk in chunks3:
        para3.add_run(chunk)

    # Paragraph 4: No placeholder (plain text)
    doc.add_paragraph("This is a plain paragraph with no placeholders.")

    # Paragraph 5: Placeholder at start and end
    # Full text: "{{FIRST_NAME}} joined {{COMPANY}} on {{DATE}}."
    para5 = doc.add_paragraph()
    p5 = para5._p
    for r in p5.findall(qn('w:r')):
        p5.remove(r)
    chunks5 = ["{{", "FIRST", "_NAME}} joined {{", "COMPANY}} on {{", "DATE}}."
    ]
    for chunk in chunks5:
        para5.add_run(chunk)

    # --- Table with split placeholders ---
    table = doc.add_table(rows=2, cols=2)

    # Cell (0,0): "Name: {{FIRST_NAME}} {{LAST_NAME}}"
    cell00 = table.cell(0, 0)
    para_c00 = cell00.paragraphs[0]
    p_c00 = para_c00._p
    for r in p_c00.findall(qn('w:r')):
        p_c00.remove(r)
    for chunk in ["Name: {{", "FIRST_NAME}} {{", "LAST", "_NAME}}"]:
        para_c00.add_run(chunk)

    # Cell (0,1): "Date: {{DATE}}"
    cell01 = table.cell(0, 1)
    para_c01 = cell01.paragraphs[0]
    p_c01 = para_c01._p
    for r in p_c01.findall(qn('w:r')):
        p_c01.remove(r)
    for chunk in ["Date: {{", "DATE}}"]:
        para_c01.add_run(chunk)

    # Cell (1,0): "Position: {{POSITION}}"
    cell10 = table.cell(1, 0)
    para_c10 = cell10.paragraphs[0]
    p_c10 = para_c10._p
    for r in p_c10.findall(qn('w:r')):
        p_c10.remove(r)
    for chunk in ["Position: {{", "POSIT", "ION}}"]:
        para_c10.add_run(chunk)

    # Cell (1,1): "Company: {{COMPANY}}"
    cell11 = table.cell(1, 1)
    para_c11 = cell11.paragraphs[0]
    p_c11 = para_c11._p
    for r in p_c11.findall(qn('w:r')):
        p_c11.remove(r)
    for chunk in ["Company: {{", "COMP", "ANY}}"]:
        para_c11.add_run(chunk)

    # --- Header with split placeholder ---
    section = doc.sections[0]
    header = section.header
    header_para = header.paragraphs[0]
    p_h = header_para._p
    for r in p_h.findall(qn('w:r')):
        p_h.remove(r)
    for chunk in ["Confidential - {{", "COMP", "ANY}} - {{", "DATE}}"]:
        header_para.add_run(chunk)

    # --- Footer with split placeholder ---
    footer = section.footer
    footer_para = footer.paragraphs[0]
    p_f = footer_para._p
    for r in p_f.findall(qn('w:r')):
        p_f.remove(r)
    for chunk in ["Prepared for: {{", "FIRST_", "NAME}} {{", "LAST_NAME}}"]:
        footer_para.add_run(chunk)

    doc.save('template.docx')
    print('Created: template.docx')


def create_data():
    data = {
        "FIRST_NAME": "Alice",
        "LAST_NAME": "Smith",
        "DATE": "2024-01-15",
        "POSITION": "Software Engineer",
        "COMPANY": "Acme Corp"
    }
    with open('data.json', 'w') as f:
        json.dump(data, f, indent=2)
    print('Created: data.json')


if __name__ == '__main__':
    create_template()
    create_data()
