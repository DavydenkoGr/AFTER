#!/usr/bin/env python3
import csv
import json
import re
from pathlib import Path
from docx import Document
from copy import deepcopy

# Determine paths relative to this script
SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPT_DIR / 'environment' / 'data'
OUTPUT_DIR = Path.cwd()  # Will be output/ when run via solve.sh

def replace_placeholders_in_paragraph(paragraph, data):
    """
    Replace all {{KEY}} placeholders in a paragraph, handling split runs.
    Returns the set of placeholder keys that were found and replaced.
    """
    text = paragraph.text
    pattern = r'\{\{([A-Z_]+)\}\}'
    matches = re.findall(pattern, text)

    if not matches:
        return set()

    replaced_keys = set()
    new_text = text

    for key in matches:
        placeholder = '{{' + key + '}}'
        if key in data:
            new_text = new_text.replace(placeholder, str(data[key]))
            replaced_keys.add(key)
        else:
            # Keep placeholder if no matching data
            replaced_keys.add(key)

    # If text changed, rebuild paragraph by clearing all runs and putting new text in first
    if new_text != text and paragraph.runs:
        paragraph.runs[0].text = new_text
        for run in paragraph.runs[1:]:
            run.text = ''

    return replaced_keys

def process_table(table, data):
    """
    Process a table (including nested tables) to replace placeholders.
    Returns set of all placeholder keys found.
    """
    all_keys = set()
    for row in table.rows:
        for cell in row.cells:
            # Process paragraphs in cell
            for para in cell.paragraphs:
                keys = replace_placeholders_in_paragraph(para, data)
                all_keys.update(keys)

            # Recurse into nested tables
            for nested_table in cell.tables:
                keys = process_table(nested_table, data)
                all_keys.update(keys)

    return all_keys

def fill_template(template_path, data_row):
    """
    Fill a template document with data from a single row.
    Returns: (filled_doc, replaced_keys_set)
    """
    # Load template and create a copy for this row
    doc = Document(str(template_path))

    all_keys = set()

    # Process main document paragraphs
    for para in doc.paragraphs:
        keys = replace_placeholders_in_paragraph(para, data_row)
        all_keys.update(keys)

    # Process tables in main document
    for table in doc.tables:
        keys = process_table(table, data_row)
        all_keys.update(keys)

    # Process headers and footers
    for section in doc.sections:
        for para in section.header.paragraphs:
            keys = replace_placeholders_in_paragraph(para, data_row)
            all_keys.update(keys)
        for para in section.footer.paragraphs:
            keys = replace_placeholders_in_paragraph(para, data_row)
            all_keys.update(keys)

    return doc, all_keys

def extract_filled_text(doc):
    """
    Extract all text content from a filled document.
    """
    text_parts = []

    # Extract from main paragraphs
    for para in doc.paragraphs:
        if para.text.strip():
            text_parts.append(para.text)

    # Extract from tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    if para.text.strip():
                        text_parts.append(para.text)

    # Extract from headers
    for section in doc.sections:
        for para in section.header.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        for para in section.footer.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)

    return '\n'.join(text_parts)

def build_fields_dict(template_path, data_row):
    """
    Build a dictionary of all placeholders found in template and their values.
    """
    doc = Document(str(template_path))
    pattern = r'\{\{([A-Z_]+)\}\}'

    all_placeholders = set()

    # Find all placeholders in template
    for para in doc.paragraphs:
        matches = re.findall(pattern, para.text)
        all_placeholders.update(matches)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    matches = re.findall(pattern, para.text)
                    all_placeholders.update(matches)

    for section in doc.sections:
        for para in section.header.paragraphs:
            matches = re.findall(pattern, para.text)
            all_placeholders.update(matches)
        for para in section.footer.paragraphs:
            matches = re.findall(pattern, para.text)
            all_placeholders.update(matches)

    # Build fields dict with values from data_row
    fields = {}
    for placeholder in sorted(all_placeholders):
        if placeholder in data_row:
            fields[placeholder] = data_row[placeholder]
        else:
            fields[placeholder] = None

    return fields

def main():
    # Read CSV data
    csv_path = DATA_DIR / 'data.csv'
    template_path = DATA_DIR / 'template.docx'
    output_path = OUTPUT_DIR / 'dataset.jsonl'

    rows = []
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    # Generate JSONL
    jsonl_records = []

    for row_idx, data_row in enumerate(rows, start=1):
        # Fill template
        filled_doc, replaced_keys = fill_template(template_path, data_row)

        # Extract filled text
        filled_text = extract_filled_text(filled_doc)

        # Build fields dictionary
        fields = build_fields_dict(template_path, data_row)

        # Create record
        record = {
            'document_id': f'row_{row_idx}',
            'fields': fields,
            'filled_text': filled_text,
            'metadata': {
                'row_number': row_idx,
                'placeholder_count': len(fields),
                'char_count': len(filled_text)
            }
        }

        jsonl_records.append(record)

    # Write JSONL
    with open(output_path, 'w') as f:
        for record in jsonl_records:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')

    # Validate JSONL by re-reading
    with open(output_path, 'r') as f:
        for line_num, line in enumerate(f, start=1):
            try:
                json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f'Line {line_num} is not valid JSON: {e}')

    print(f'Successfully generated {output_path} with {len(jsonl_records)} records')

if __name__ == '__main__':
    main()
