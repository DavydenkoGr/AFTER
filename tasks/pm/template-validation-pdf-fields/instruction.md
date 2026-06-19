# Template Validation: Docx Placeholders to PDF Form Fields

## Problem Statement

You are given a Word template (`.docx`) and a PDF form (`.pdf`). The Word template contains placeholders in the format `{{PLACEHOLDER_NAME}}` that are intended to populate corresponding form fields in the PDF.

Your task is to validate that:
1. Every placeholder found in the docx has a corresponding AcroForm field in the PDF
2. Field types are compatible (e.g., boolean-like placeholders map to checkbox fields, string placeholders to text fields)
3. No orphaned PDF fields exist (fields in the PDF with no matching docx placeholder)
4. All placeholders are correctly extracted, including those split across multiple runs in tables, headers, and footers

## Input Files

- `environment/data/template.docx` — Word template with `{{PLACEHOLDER}}` markers
- `environment/data/form_template.pdf` — PDF form with AcroForm fields

## Output File

- `validation_report.json` — JSON report with validation results

## Validation Report Format

The output JSON must contain:

```json
{
  "matched_fields": [
    {"placeholder_name": "CANDIDATE_NAME", "pdf_field_name": "candidate_name", "field_type": "text", "compatible": true}
  ],
  "type_mismatches": [
    {"placeholder_name": "AGREE", "pdf_field_name": "agree", "expected_type": "checkbox", "actual_type": "text", "reason": "Boolean placeholder should map to checkbox field"}
  ],
  "missing_fields": [
    {"placeholder_name": "MISSING_FIELD", "reason": "No corresponding PDF field found"}
  ],
  "orphaned_fields": [
    {"pdf_field_name": "unused_field", "field_type": "text", "reason": "No docx placeholder references this field"}
  ],
  "summary": {
    "total_docx_placeholders": 5,
    "total_pdf_fields": 6,
    "matched_count": 4,
    "mismatch_count": 0,
    "missing_count": 1,
    "orphaned_count": 1,
    "validation_passed": false
  }
}
```

## Placeholder Extraction Rules

- Placeholders have the format `{{UPPERCASE_NAME}}` (uppercase letters, digits, underscores)
- Extract from: paragraphs, table cells (including nested tables), headers, and footers
- Handle split placeholders (text fragmented across XML runs)
- Normalize placeholder names to snake_case for comparison
- Remove common prefixes like `form_` or `field_` if present

## Field Type Compatibility

- **Checkbox fields**: Placeholders with names containing `agree`, `confirm`, `check`, `accept`, `consent`, `approved`, `approved_by`, or ending in `_flag`, `_bool`, `_checkbox`
- **Text/Textarea fields**: All other placeholders
- **Other field types**: Button, signature, radio, dropdown — treat as text-compatible for now

## Constraints

- Validation must be deterministic
- Report must include all findings (matched, mismatches, missing, orphaned)
- Validation passes only if: all docx placeholders have matching PDF fields, no type mismatches, and no orphaned fields
- Field name normalization: convert to lowercase, replace spaces with underscores, strip `form_` or `field_` prefixes
