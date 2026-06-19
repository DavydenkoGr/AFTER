#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

from pathlib import Path
import random
from datetime import date, timedelta
from openpyxl import Workbook
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

Path('environment/data').mkdir(parents=True, exist_ok=True)

random.seed(42)

employees = [
    ('Alice Johnson', 'Engineering', 95000, '2019-03-15'),
    ('Bob Martinez', 'Marketing', 72000, '2020-07-01'),
    ('Carol White', 'Finance', 88500, '2018-11-20'),
    ('David Lee', 'Engineering', 102000, '2017-05-10'),
    ('Eva Brown', 'HR', 65000, '2021-01-25'),
    ('Frank Davis', 'Marketing', 78000, '2019-09-30'),
]

wb = Workbook()
ws = wb.active
ws.title = 'Employees'
ws.append(['Name', 'Department', 'Salary', 'HireDate'])
for emp in employees:
    ws.append(list(emp))

wb.save('environment/data/employee_roster.xlsx')
print('Created environment/data/employee_roster.xlsx')

import lxml.etree as etree

doc = Document()

doc.add_heading('Employee Report', 0)

# Add paragraphs with placeholders — deliberately split some across runs
# to test robust replacement

def add_split_paragraph(doc, label, placeholder):
    """Add a paragraph where the placeholder is split across runs."""
    para = doc.add_paragraph()
    run1 = para.add_run(label + ': ')
    # Split the placeholder across two runs
    mid = len(placeholder) // 2
    run2 = para.add_run(placeholder[:mid])
    run3 = para.add_run(placeholder[mid:])
    return para

def add_normal_paragraph(doc, label, placeholder):
    """Add a paragraph with placeholder in a single run."""
    para = doc.add_paragraph()
    run = para.add_run(label + ': ' + placeholder)
    return para

add_split_paragraph(doc, 'Employee Name', '{{EMPLOYEE_NAME}}')
add_split_paragraph(doc, 'Department', '{{DEPARTMENT}}')
add_normal_paragraph(doc, 'Salary', '{{SALARY}}')
add_split_paragraph(doc, 'Hire Date', '{{HIRE_DATE}}')

doc.add_paragraph('This report is confidential and for internal use only.')

doc.save('environment/data/report_template.docx')
print('Created environment/data/report_template.docx')
print('Employees:', [e[0] for e in employees])


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
