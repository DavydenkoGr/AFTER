#!/usr/bin/env python3
"""Template filler with robust placeholder replacement handling split runs."""

import json
import re
from pathlib import Path
from docx import Document
from docx.document import Document as DocumentType


def fill_template(doc_path: str, data_dict: dict) -> DocumentType:
    """
    Fill a Word document template with placeholder replacement.

    Handles split placeholders across XML runs, tables (including nested),
    headers, and footers.

    Args:
        doc_path: Path to the template .docx file
        data_dict: Dictionary mapping placeholder keys (without braces) to values

    Returns:
        A Document object with placeholders replaced

    Raises:
        FileNotFoundError: If the template file does not exist
        ValueError: If data_dict is not a valid dictionary
    """
    if not isinstance(data_dict, dict):
        raise ValueError("data_dict must be a dictionary")

    if not Path(doc_path).exists():
        raise FileNotFoundError(f"Template file not found: {doc_path}")

    doc = Document(doc_path)

    def replace_in_paragraph(para):
        """Replace placeholders in a single paragraph using paragraph-level reconstruction."""
        text = para.text

        # Find all placeholders using regex
        pattern = r'\{\{([A-Z_]+)\}\}'
        matches = list(re.finditer(pattern, text))

        if not matches:
            return

        # Build new text with replacements
        new_text = text
        for match in matches:
            key = match.group(1)
            placeholder = match.group(0)
            if key in data_dict:
                new_text = new_text.replace(placeholder, str(data_dict[key]))

        # If text changed, rebuild paragraph at run level
        if new_text != text:
            runs = para.runs
            if runs:
                # Put all new text in first run, clear others
                runs[0].text = new_text
                for run in runs[1:]:
                    run.text = ''

    def process_table(table):
        """Process table including nested tables recursively."""
        for row in table.rows:
            for cell in row.cells:
                # Process paragraphs in cell first
                for para in cell.paragraphs:
                    replace_in_paragraph(para)

                # Then recurse into nested tables
                for nested_table in cell.tables:
                    process_table(nested_table)

    # Process main document paragraphs
    for para in doc.paragraphs:
        replace_in_paragraph(para)

    # Process tables in main document
    for table in doc.tables:
        process_table(table)

    # Process headers and footers
    for section in doc.sections:
        # Process header
        for para in section.header.paragraphs:
            replace_in_paragraph(para)

        # Process footer
        for para in section.footer.paragraphs:
            replace_in_paragraph(para)

    return doc


def main():
    """Main function to fill templates and generate results."""
    root = Path(__file__).resolve().parent
    data_dir = root / 'environment' / 'data'

    # Define test data for each template
    test_cases = [
        {
            'template': 'template_with_splits.docx',
            'output': 'filled_splits.docx',
            'data': {'FIRST_NAME': 'John', 'LAST_NAME': 'Doe'}
        },
        {
            'template': 'template_with_table.docx',
            'output': 'filled_table.docx',
            'data': {'EMPLOYEE_NAME': 'Jane Smith', 'DEPARTMENT': 'Engineering', 'NESTED_VALUE': 'Nested Data'}
        },
        {
            'template': 'template_with_header.docx',
            'output': 'filled_header.docx',
            'data': {'COMPANY_NAME': 'Acme Corp'}
        },
        {
            'template': 'template_with_footer.docx',
            'output': 'filled_footer.docx',
            'data': {'PAGE_NUMBER': '1', 'FOOTER_TEXT': 'Confidential'}
        },
        {
            'template': 'simple_template.docx',
            'output': 'filled_simple.docx',
            'data': {'FIRST_NAME': 'Alice', 'LAST_NAME': 'Johnson', 'COMPANY_NAME': 'Tech Inc', 'USER_ID': '12345'}
        }
    ]

    results = []

    for test_case in test_cases:
        template_path = str(data_dir / test_case['template'])
        output_path = test_case['output']
        data = test_case['data']

        try:
            doc = fill_template(template_path, data)
            doc.save(output_path)

            results.append({
                'template': test_case['template'],
                'output': output_path,
                'status': 'success',
                'data_keys': list(data.keys()),
                'error': None
            })
        except Exception as e:
            results.append({
                'template': test_case['template'],
                'output': output_path,
                'status': 'failed',
                'data_keys': list(data.keys()),
                'error': str(e)
            })

    # Write results to JSON
    with open('fill_results.json', 'w') as f:
        json.dump({'results': results}, f, indent=2)

    print(f"Filled {len([r for r in results if r['status'] == 'success'])} templates successfully.")


if __name__ == '__main__':
    main()