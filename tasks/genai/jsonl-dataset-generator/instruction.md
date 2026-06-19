# JSONL Dataset Generator from Templated Documents

## Problem Statement

You must create a tool that generates a JSONL fine-tuning dataset by:
1. Reading a Word document template containing placeholders (e.g., `{{CANDIDATE_NAME}}`, `{{POSITION}}`)
2. Reading a CSV file with multiple rows of data
3. For each CSV row, filling the template by replacing all placeholders with corresponding values
4. Extracting the filled document content and metadata
5. Serializing each filled document as a JSON record in JSONL format
6. Validating that the output JSONL can be parsed line-by-line independently

## Input Files

**environment/data/template.docx**
- A Word document containing placeholder text in the format `{{PLACEHOLDER_NAME}}`
- Placeholders may appear in paragraphs, tables (including nested tables), headers, and footers
- Placeholders may be split across multiple internal XML runs due to Word's formatting
- The template should be reusable for multiple data rows

**environment/data/data.csv**
- A CSV file with a header row and one or more data rows
- Column names correspond to placeholder names (case-sensitive, uppercase)
- Example structure:
  ```
  CANDIDATE_NAME,POSITION,DEPARTMENT,SALARY
  John Doe,Senior Engineer,Engineering,120000
  Jane Smith,Product Manager,Product,110000
  ```

## Output Format

**dataset.jsonl**
- A JSONL file (JSON Lines format) where each line is a valid, independently parseable JSON object
- Each line represents one filled document record
- Each JSON object must contain:
  - `document_id` (string): unique identifier for the record (e.g., row index or generated UUID)
  - `fields` (object): a dictionary mapping placeholder names to their filled values
  - `filled_text` (string): the complete text content of the filled document (all paragraphs concatenated)
  - `metadata` (object): additional metadata including:
    - `row_number` (integer): the CSV row number (1-indexed, where row 1 is the first data row after header)
    - `placeholder_count` (integer): number of placeholders that were replaced
    - `char_count` (integer): character count of `filled_text`

## Constraints

1. **Placeholder Replacement**: All placeholders matching the pattern `{{KEY}}` must be replaced with the corresponding CSV column value. If a placeholder exists in the template but no matching column exists in the CSV, leave it unchanged.
2. **Robust Placeholder Handling**: Placeholders may be split across multiple runs in the Word document. Your solution must handle this correctly by working at the paragraph level, not the run level.
3. **Document Structure**: Process all document content including:
   - Main document paragraphs
   - Tables and nested tables
   - Headers and footers
4. **JSONL Validity**: Every line in the output JSONL must be independently parseable as valid JSON. The file must end with a newline character.
5. **Field Extraction**: The `fields` object must contain all placeholders found in the template and their replaced values.
6. **Text Extraction**: The `filled_text` must be the concatenation of all paragraph text from the filled document (in order, separated by newlines).
7. **Deterministic Output**: For the same inputs, the output must be deterministic (same document_id generation, same field ordering if using ordered structures).

## Example

Given:
- Template with placeholders: `{{CANDIDATE_NAME}}` and `{{POSITION}}`
- CSV row: `CANDIDATE_NAME,POSITION` → `Alice Johnson,Lead Developer`

Expected JSONL line:
```json
{"document_id": "row_1", "fields": {"CANDIDATE_NAME": "Alice Johnson", "POSITION": "Lead Developer"}, "filled_text": "Alice Johnson applied for the position of Lead Developer.", "metadata": {"row_number": 1, "placeholder_count": 2, "char_count": 56}}
```

## Validation

Your solution will be tested on:
- Correct placeholder replacement across all document sections
- Proper handling of split placeholders
- Valid JSONL output with correct schema
- Line-by-line JSONL parsing
- Accurate metadata and field extraction
- Edge cases (empty values, special characters, multiple occurrences of the same placeholder)
