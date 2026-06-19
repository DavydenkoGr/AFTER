#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

#!/usr/bin/env python3
"""Generate test Word documents with various placeholder configurations."""

from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_template_with_splits():
    """Create a template with intentionally split placeholders."""
    doc = Document()
    para = doc.add_paragraph()

    # Add split placeholder: {{FIRST_NAME}}
    # Split across multiple runs to simulate Word's behavior
    run1 = para.add_run('{{FIRST')
    run2 = para.add_run('_NAME}}')
    run1.font.size = Pt(12)
    run2.font.size = Pt(12)

    para.add_run(' ')

    # Add another split placeholder: {{LAST_NAME}}
    run3 = para.add_run('{{LAST')
    run4 = para.add_run('_NAME}}')
    run3.font.italic = True
    run4.font.italic = True

    doc.save('environment/data/template_with_splits.docx')
    print("Created template_with_splits.docx")

def create_template_with_table():
    """Create a template with placeholders in nested tables."""
    doc = Document()
    doc.add_paragraph('Template with Table')

    # Add main table
    table = doc.add_table(rows=3, cols=2)
    table.style = 'Light Grid Accent 1'

    # First row
    table.rows[0].cells[0].text = 'Name'
    table.rows[0].cells[1].text = '{{EMPLOYEE_NAME}}'

    # Second row
    table.rows[1].cells[0].text = 'Department'
    table.rows[1].cells[1].text = '{{DEPARTMENT}}'

    # Third row with nested table
    table.rows[2].cells[0].text = 'Nested'
    nested_cell = table.rows[2].cells[1]
    nested_cell.text = ''
    nested_table = nested_cell.add_table(rows=1, cols=1)
    nested_table.rows[0].cells[0].text = 'Nested: {{NESTED_VALUE}}'

    doc.save('environment/data/template_with_table.docx')
    print("Created template_with_table.docx")

def create_template_with_header():
    """Create a template with placeholder in header."""
    doc = Document()

    # Add header
    section = doc.sections[0]
    header = section.header
    header_para = header.paragraphs[0]
    header_para.text = 'Document for {{COMPANY_NAME}}'

    # Add body
    doc.add_paragraph('This is the document body.')
    doc.add_paragraph('Placeholder in header: {{COMPANY_NAME}}')

    doc.save('environment/data/template_with_header.docx')
    print("Created template_with_header.docx")

def create_template_with_footer():
    """Create a template with placeholder in footer."""
    doc = Document()

    # Add footer
    section = doc.sections[0]
    footer = section.footer
    footer_para = footer.paragraphs[0]
    footer_para.text = 'Page {{PAGE_NUMBER}} - {{FOOTER_TEXT}}'

    # Add body
    doc.add_paragraph('This is the document body.')
    doc.add_paragraph('Footer contains placeholders.')

    doc.save('environment/data/template_with_footer.docx')
    print("Created template_with_footer.docx")

def create_simple_template():
    """Create a simple template with unsplit placeholders."""
    doc = Document()

    doc.add_paragraph('Hello {{FIRST_NAME}} {{LAST_NAME}}!')
    doc.add_paragraph('Welcome to {{COMPANY_NAME}}.')
    doc.add_paragraph('Your ID is {{USER_ID}}.')

    doc.save('environment/data/simple_template.docx')
    print("Created simple_template.docx")

if __name__ == '__main__':
    Path('environment/data').mkdir(parents=True, exist_ok=True)

    create_template_with_splits()
    create_template_with_table()
    create_template_with_header()
    create_template_with_footer()
    create_simple_template()

    print("\nAll template files created successfully.")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
