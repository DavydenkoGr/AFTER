# Extract and Validate AcroForm Fields from PDF

## Problem Statement

You are given a filled AcroForm PDF file. Your task is to:

1. Extract all field names and their values from the PDF using the appropriate PDF library.
2. Convert the extracted fields into a tabular structure (DataFrame).
3. Validate the extracted fields against a predefined schema that specifies:
   - Data types (e.g., integer, string, float)
   - Value ranges (e.g., positive integers, values between 0 and 100)
   - Format constraints (e.g., valid email format)
   - Enum constraints (e.g., field must be one of a set of allowed values)
   - Uniqueness constraints where applicable
4. Collect all validation violations and produce a structured JSON report.

## Input Files

- `environment/data/form-template.pdf` — A filled AcroForm PDF containing form field values.

## Output Files

- `violations.json` — A JSON array of violation objects. Each violation must include:
  - `row_index`: The row index in the extracted data (typically 0 for a single-row form).
  - `field_name`: The name of the field that failed validation.
  - `check_type`: The type of check that failed (e.g., `"type_check"`, `"range_check"`, `"enum_check"`, `"format_check"`, `"field_uniqueness"`).
  - `expected`: A description of what was expected (e.g., `"integer"`, `"email format"`, `"one of: [A, B, C]"`).
  - `actual_value`: The actual value extracted from the PDF.

## Constraints

- The PDF is a valid AcroForm with at least one filled field.
- Field extraction must use the PDF library's native AcroForm API (not text extraction).
- Validation must be schema-based and deterministic.
- All violations must be collected in a single pass (do not stop at the first violation).
- The JSON output must be valid and parseable.
- If no violations are found, output an empty array `[]`.

## Observable Contract

- **Input**: A PDF file named `environment/data/form-template.pdf`.
- **Output**: A JSON file named `violations.json` containing an array of violation objects.
- **Success**: The JSON file is valid, contains all violations found, and each violation object has the required fields.
