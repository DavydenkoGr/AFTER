#!/usr/bin/env python3
import json
import re
from pathlib import Path
from docx import Document
from pypdf import PdfReader

# Resolve paths relative to script location
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / 'environment' / 'data'

def extract_placeholders_from_docx(docx_path):
    """
    Extract all {{PLACEHOLDER}} names from a Word document.
    Handles split placeholders across runs, tables (nested), headers, and footers.
    Returns a set of normalized placeholder names.
    """
    doc = Document(docx_path)
    placeholders = set()
    pattern = r'\{\{([A-Z0-9_]+)\}\}'

    def extract_from_paragraph(para):
        """Extract placeholders from a paragraph by concatenating all runs."""
        # Concatenate all run text to handle split placeholders
        full_text = para.text
        matches = re.findall(pattern, full_text)
        for match in matches:
            placeholders.add(match.lower())

    def process_table(table):
        """Process table including nested tables."""
        for row in table.rows:
            for cell in row.cells:
                # Process paragraphs in cell
                for para in cell.paragraphs:
                    extract_from_paragraph(para)
                # Recurse into nested tables
                for nested_table in cell.tables:
                    process_table(nested_table)

    # Process main document paragraphs
    for para in doc.paragraphs:
        extract_from_paragraph(para)

    # Process tables
    for table in doc.tables:
        process_table(table)

    # Process headers and footers
    for section in doc.sections:
        for para in section.header.paragraphs:
            extract_from_paragraph(para)
        for para in section.footer.paragraphs:
            extract_from_paragraph(para)

    return placeholders

def get_pdf_fields(pdf_path):
    """
    Extract all AcroForm field names and types from a PDF.
    Returns a dict: {field_name: field_type}
    """
    reader = PdfReader(pdf_path)
    fields_dict = {}

    try:
        fields = reader.get_fields()
        if fields:
            for field_name, field_obj in fields.items():
                # Normalize field name
                normalized_name = normalize_field_name(field_name)

                # Determine field type
                field_type = 'text'  # default
                try:
                    if '/FT' in field_obj:
                        ft = field_obj['/FT']
                        if isinstance(ft, str):
                            ft_str = ft
                        else:
                            ft_str = str(ft)

                        if '/Btn' in ft_str:
                            field_type = 'checkbox'
                        elif '/Tx' in ft_str:
                            field_type = 'text'
                        elif '/Ch' in ft_str:
                            field_type = 'choice'
                        elif '/Sig' in ft_str:
                            field_type = 'signature'
                except (KeyError, AttributeError, TypeError):
                    # If we can't determine type, default to text
                    field_type = 'text'

                fields_dict[normalized_name] = {
                    'original_name': field_name,
                    'type': field_type
                }
    except (AttributeError, KeyError, TypeError):
        # If get_fields() fails due to malformed PDF, return empty dict
        pass

    return fields_dict

def normalize_field_name(name):
    """
    Normalize field name for comparison:
    - Convert to lowercase
    - Replace spaces with underscores
    - Remove common prefixes
    """
    normalized = name.lower().replace(' ', '_')
    # Remove common prefixes
    for prefix in ['form_', 'field_', 'pdf_']:
        if normalized.startswith(prefix):
            normalized = normalized[len(prefix):]
    return normalized

def is_checkbox_placeholder(placeholder_name):
    """
    Determine if a placeholder should map to a checkbox field.
    """
    checkbox_keywords = [
        'agree', 'confirm', 'check', 'accept', 'consent',
        'approved', 'approved_by', 'flag', 'bool', 'checkbox'
    ]

    lower_name = placeholder_name.lower()

    # Check if name contains checkbox keywords
    for keyword in checkbox_keywords:
        if keyword in lower_name:
            return True

    # Check if name ends with checkbox-related suffixes
    if lower_name.endswith(('_flag', '_bool', '_checkbox')):
        return True

    return False

def validate_template(docx_path, pdf_path):
    """
    Validate that docx placeholders match pdf form fields.
    Returns a validation report dict.
    """
    # Extract placeholders from docx
    docx_placeholders = extract_placeholders_from_docx(docx_path)

    # Extract fields from pdf
    pdf_fields = get_pdf_fields(pdf_path)

    # Initialize report
    matched_fields = []
    type_mismatches = []
    missing_fields = []
    orphaned_fields = []

    # Check each docx placeholder
    matched_placeholder_names = set()
    for placeholder in docx_placeholders:
        if placeholder in pdf_fields:
            matched_placeholder_names.add(placeholder)
            pdf_field = pdf_fields[placeholder]

            # Check type compatibility
            expected_type = 'checkbox' if is_checkbox_placeholder(placeholder) else 'text'
            actual_type = pdf_field['type']

            if expected_type == 'checkbox' and actual_type != 'checkbox':
                type_mismatches.append({
                    'placeholder_name': placeholder,
                    'pdf_field_name': placeholder,
                    'expected_type': expected_type,
                    'actual_type': actual_type,
                    'reason': f'Boolean placeholder should map to checkbox field, got {actual_type}'
                })
            elif expected_type == 'text' and actual_type == 'checkbox':
                type_mismatches.append({
                    'placeholder_name': placeholder,
                    'pdf_field_name': placeholder,
                    'expected_type': expected_type,
                    'actual_type': actual_type,
                    'reason': f'Text placeholder should not map to checkbox field'
                })
            else:
                matched_fields.append({
                    'placeholder_name': placeholder,
                    'pdf_field_name': placeholder,
                    'field_type': actual_type,
                    'compatible': True
                })
        else:
            missing_fields.append({
                'placeholder_name': placeholder,
                'reason': 'No corresponding PDF field found'
            })

    # Check for orphaned PDF fields
    for pdf_field_name, pdf_field_info in pdf_fields.items():
        if pdf_field_name not in matched_placeholder_names:
            orphaned_fields.append({
                'pdf_field_name': pdf_field_name,
                'field_type': pdf_field_info['type'],
                'reason': 'No docx placeholder references this field'
            })

    # Build summary
    validation_passed = (
        len(missing_fields) == 0 and
        len(type_mismatches) == 0 and
        len(orphaned_fields) == 0
    )

    summary = {
        'total_docx_placeholders': len(docx_placeholders),
        'total_pdf_fields': len(pdf_fields),
        'matched_count': len(matched_fields),
        'mismatch_count': len(type_mismatches),
        'missing_count': len(missing_fields),
        'orphaned_count': len(orphaned_fields),
        'validation_passed': validation_passed
    }

    report = {
        'matched_fields': matched_fields,
        'type_mismatches': type_mismatches,
        'missing_fields': missing_fields,
        'orphaned_fields': orphaned_fields,
        'summary': summary
    }

    return report

def main():
    # Validate template
    docx_path = DATA_DIR / 'template.docx'
    pdf_path = DATA_DIR / 'form_template.pdf'

    report = validate_template(docx_path, pdf_path)

    # Write report
    with open('validation_report.json', 'w') as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()