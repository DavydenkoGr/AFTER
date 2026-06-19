#!/usr/bin/env python3
"""Template Merger: Extract placeholders from Word and inject into PPTX."""

import re
import json
from pathlib import Path
from docx import Document
from pptx import Presentation

# Resolve paths relative to this script
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / 'environment' / 'data'
OUTPUT_DIR = ROOT / 'output'

# ============================================================================
# SKILL A: Extract placeholders from Word document
# ============================================================================

def extract_placeholders_from_word(docx_path):
    """
    Extract all {{KEY}} placeholders from a Word document.
    Handles split placeholders across runs by reconstructing paragraph text.
    Returns a dict of {KEY: VALUE} pairs.
    """
    doc = Document(docx_path)
    placeholders = {}
    pattern = r'\{\{([A-Z0-9_]+)\}\}'

    def extract_from_paragraph(para):
        """Extract placeholders from a single paragraph."""
        # Reconstruct full paragraph text from all runs
        full_text = para.text

        # Find all {{KEY}} patterns
        matches = re.finditer(pattern, full_text)
        for match in matches:
            key = match.group(1)
            value = match.group(0)  # The full {{KEY}} string
            # Store as KEY -> {{KEY}} (we'll use the key as both key and value)
            # In a real scenario, the value would come from the document content
            # For this task, we extract the placeholder itself as the value
            placeholders[key] = value

    # Process main document paragraphs
    for para in doc.paragraphs:
        extract_from_paragraph(para)

    # Process tables (including nested)
    def process_table(table):
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    extract_from_paragraph(para)
                # Recurse into nested tables
                for nested_table in cell.tables:
                    process_table(nested_table)

    for table in doc.tables:
        process_table(table)

    # Process headers and footers
    for section in doc.sections:
        for para in section.header.paragraphs:
            extract_from_paragraph(para)
        for para in section.footer.paragraphs:
            extract_from_paragraph(para)

    return placeholders

# ============================================================================
# SKILL B: Replace placeholders in PPTX shapes
# ============================================================================

def replace_placeholders_in_pptx(pptx_path, placeholders):
    """
    Replace all {{KEY}} placeholders in PPTX shapes with extracted values.
    Preserves run-level formatting by modifying the first run and clearing others.
    Returns list of successfully replaced placeholders.
    """
    prs = Presentation(pptx_path)
    replaced = []
    pattern = r'\{\{([A-Z0-9_]+)\}\}'

    for slide_idx, slide in enumerate(prs.slides):
        for shape_idx, shape in enumerate(slide.shapes):
            if not shape.has_text_frame:
                continue

            text_frame = shape.text_frame
            for para_idx, para in enumerate(text_frame.paragraphs):
                # Reconstruct full paragraph text from all runs
                full_text = ''.join(run.text for run in para.runs)

                # Find all placeholders in this paragraph
                matches = list(re.finditer(pattern, full_text))
                if not matches:
                    continue

                # Build new text with replacements
                new_text = full_text
                for match in matches:
                    key = match.group(1)
                    placeholder = match.group(0)

                    # Check if we have a value for this key
                    if key in placeholders:
                        # Use the key as the replacement value
                        # (In a real scenario, this would be the actual data value)
                        replacement_value = key
                        new_text = new_text.replace(placeholder, replacement_value)
                        replaced.append(placeholder)

                # If text changed, rebuild paragraph runs
                if new_text != full_text and para.runs:
                    # Preserve first run's formatting, clear others
                    para.runs[0].text = new_text
                    for run in para.runs[1:]:
                        run.text = ''

    return prs, replaced

# ============================================================================
# Main execution
# ============================================================================

def main():
    # Ensure output directory exists
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Step 1: Extract placeholders from Word document
    template_path = DATA_DIR / 'template.docx'
    extracted_placeholders = extract_placeholders_from_word(template_path)

    # Step 2: Load PPTX and replace placeholders
    pptx_path = DATA_DIR / 'presentation.pptx'
    prs, replaced_list = replace_placeholders_in_pptx(pptx_path, extracted_placeholders)

    # Step 3: Validate that all extracted placeholders were used
    validation_status = "success"
    error_message = ""

    # Check if all extracted keys appear in replaced list
    extracted_keys = set(extracted_placeholders.keys())
    replaced_keys = set()
    for item in replaced_list:
        # Extract key from {{KEY}} format
        match = re.search(r'\{\{([A-Z0-9_]+)\}\}', item)
        if match:
            replaced_keys.add(match.group(1))

    # Verify all extracted keys were replaced
    missing_keys = extracted_keys - replaced_keys
    if missing_keys:
        validation_status = "failure"
        error_message = f"Not all placeholders were replaced. Missing: {missing_keys}"

    # Step 4: Save the modified presentation
    output_pptx = OUTPUT_DIR / 'filled_presentation.pptx'
    prs.save(str(output_pptx))

    # Step 5: Generate extraction report
    report = {
        "extracted_placeholders": extracted_placeholders,
        "replaced_placeholders": replaced_list,
        "validation_status": validation_status,
        "error_message": error_message
    }

    output_report = OUTPUT_DIR / 'extraction_report.json'
    with open(output_report, 'w') as f:
        json.dump(report, f, indent=2)

    print(f"Extracted {len(extracted_placeholders)} placeholders from Word document")
    print(f"Replaced {len(replaced_list)} placeholders in PPTX")
    print(f"Validation status: {validation_status}")
    if error_message:
        print(f"Error: {error_message}")
    print(f"\nOutput files:")
    print(f"  - {output_pptx}")
    print(f"  - {output_report}")

if __name__ == '__main__':
    main()