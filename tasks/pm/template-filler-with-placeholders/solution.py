#!/usr/bin/env python3
"""Robust template filler that handles split placeholders in Word documents."""

import json
import re
from docx import Document


def fill_template(template_path, data_path, output_path):
    """Fill Word template handling split placeholders in body, tables, headers, footers."""

    # Load replacement data
    with open(data_path) as f:
        data = json.load(f)

    # Load template document
    doc = Document(template_path)

    def replace_in_para(para):
        """Replace all {{KEY}} placeholders in a paragraph, even if split across runs."""
        # Work at paragraph level to handle split placeholders
        text = para.text
        pattern = r'\{\{([A-Z_]+)\}\}'

        if not re.search(pattern, text):
            return  # No placeholders in this paragraph

        # Build new text with all replacements applied
        new_text = text
        for match in re.finditer(pattern, text):
            key = match.group(1)
            placeholder = match.group(0)
            if key in data:
                new_text = new_text.replace(placeholder, str(data[key]))

        # If text changed, rebuild paragraph runs
        if new_text != text:
            runs = para.runs
            if runs:
                # Put all new text in first run, clear the rest
                runs[0].text = new_text
                for run in runs[1:]:
                    run.text = ''

    def process_table(table):
        """Process a table including any nested tables."""
        for row in table.rows:
            for cell in row.cells:
                # Process paragraphs in cell
                for para in cell.paragraphs:
                    replace_in_para(para)
                # Recurse into nested tables
                for nested_table in cell.tables:
                    process_table(nested_table)

    # Process main document body paragraphs
    for para in doc.paragraphs:
        replace_in_para(para)

    # Process all tables (with nesting support)
    for table in doc.tables:
        process_table(table)

    # Process headers and footers in all sections
    for section in doc.sections:
        # Header
        for para in section.header.paragraphs:
            replace_in_para(para)
        # Footer
        for para in section.footer.paragraphs:
            replace_in_para(para)

    # Save output
    doc.save(output_path)
    print(f'Saved filled document to {output_path}')


if __name__ == '__main__':
    fill_template('../environment/data/template.docx', '../environment/data/data.json', 'output.docx')
