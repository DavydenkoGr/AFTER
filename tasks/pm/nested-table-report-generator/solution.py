"""Solution: Build and populate a nested-table Word document with split-run placeholder replacement."""

import re
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy


def add_run_with_split(paragraph, text, split_at):
    """Add text to paragraph as two runs, split at split_at index."""
    run1 = paragraph.add_run(text[:split_at])
    run2 = paragraph.add_run(text[split_at:])
    return run1, run2


def replace_in_paragraph(para, data):
    """Replace all {{KEY}} placeholders in a paragraph, handling split runs."""
    text = para.text
    pattern = r'\{\{([A-Z_]+)\}\}'
    matches = re.findall(pattern, text)

    if not matches:
        return

    new_text = text
    for key in matches:
        placeholder = '{{' + key + '}}'
        if key in data:
            new_text = new_text.replace(placeholder, str(data[key]))

    if new_text != text:
        runs = para.runs
        if runs:
            runs[0].text = new_text
            for run in runs[1:]:
                run.text = ''


def process_table(table, data):
    """Recursively process a table and all nested tables."""
    for row in table.rows:
        for cell in row.cells:
            for para in cell.paragraphs:
                replace_in_paragraph(para, data)
            # Recurse into nested tables
            for nested_table in cell.tables:
                process_table(nested_table, data)


def build_document():
    """Build the template document with nested tables and split placeholders."""
    doc = Document()

    departments = [
        {
            'name': 'Engineering',
            'emp_name': '{{EMP_NAME}}',
            'emp_salary': '{{EMP_SALARY}}',
        },
        {
            'name': 'Marketing',
            'emp_name': '{{EMP_NAME}}',
            'emp_salary': '{{EMP_SALARY}}',
        },
    ]

    # Create outer table: 2 rows, 1 column
    outer_table = doc.add_table(rows=2, cols=1)

    for dept_idx, dept in enumerate(departments):
        outer_cell = outer_table.rows[dept_idx].cells[0]

        # Add department heading paragraph
        heading_para = outer_cell.paragraphs[0]
        heading_para.text = f"Department: {dept['name']}"

        # Add inner table: 2 rows, 2 columns
        inner_table = outer_cell.add_table(rows=2, cols=2)

        # Header row
        inner_table.rows[0].cells[0].paragraphs[0].text = 'Name'
        inner_table.rows[0].cells[1].paragraphs[0].text = 'Salary'

        # Data row with split placeholders
        name_cell = inner_table.rows[1].cells[0]
        salary_cell = inner_table.rows[1].cells[1]

        # Split {{EMP_NAME}} across two runs: '{{EMP_' and 'NAME}}'
        name_para = name_cell.paragraphs[0]
        name_para.add_run('{{EMP_')
        name_para.add_run('NAME}}')

        # Split {{EMP_SALARY}} across two runs: '{{EMP_SAL' and 'ARY}}'
        salary_para = salary_cell.paragraphs[0]
        salary_para.add_run('{{EMP_SAL')
        salary_para.add_run('ARY}}')

    return doc


def main():
    # Data for replacement — keyed by department order
    dept_data = [
        {'EMP_NAME': 'Alice Johnson', 'EMP_SALARY': '95000'},
        {'EMP_NAME': 'Bob Smith', 'EMP_SALARY': '72000'},
    ]

    # Build the template document
    doc = build_document()

    # Process each outer table row separately with its own data
    outer_table = doc.tables[0]
    for dept_idx, row in enumerate(outer_table.rows):
        data = dept_data[dept_idx]
        for cell in row.cells:
            # Process paragraphs in outer cell
            for para in cell.paragraphs:
                replace_in_paragraph(para, data)
            # Process nested tables
            for nested_table in cell.tables:
                process_table(nested_table, data)

    doc.save('report.docx')
    print('report.docx created successfully')


if __name__ == '__main__':
    main()
