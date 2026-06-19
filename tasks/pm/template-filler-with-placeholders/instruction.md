# Robust Template Filler with Split Placeholders

## Problem Statement

You are given a Word document (`environment/data/template.docx`) that serves as a template. The template contains placeholders of the form `{{KEY}}` (e.g., `{{FIRST_NAME}}`, `{{LAST_NAME}}`, `{{DATE}}`, `{{POSITION}}`, `{{COMPANY}}`). These placeholders are **intentionally fragmented across multiple XML runs** inside the document — meaning a naive search through individual runs will fail to find them.

Your task is to implement a Python script (`solution.py`) that:

1. Reads the provided `environment/data/template.docx` input file.
2. Reads replacement values from the provided `environment/data/data.json` input file.
3. Replaces every occurrence of each `{{KEY}}` placeholder with its corresponding value from `environment/data/data.json`, regardless of whether the placeholder is split across runs.
4. Handles placeholders in:
   - Regular body paragraphs
   - Table cells (including nested tables)
   - Document headers and footers
5. Writes the filled document to `output.docx`.

## Input Format

### `environment/data/template.docx`
A Word document containing:
- Body paragraphs with split placeholders
- A table (possibly with nested tables) containing split placeholders in cells
- A header and/or footer with split placeholders

### `environment/data/data.json`
A JSON object mapping placeholder keys (without braces) to their replacement string values. Example:
```json
{
  "FIRST_NAME": "Alice",
  "LAST_NAME": "Smith",
  "DATE": "2024-01-15",
  "POSITION": "Engineer",
  "COMPANY": "Acme Corp"
}
```

## Output Format

### `output.docx`
A Word document identical in structure to `environment/data/template.docx` but with all `{{KEY}}` placeholders replaced by their values. No placeholder fragments (e.g., `{{FIRST`, `NAME}}`) should remain anywhere in the document.

## Constraints

- Placeholders follow the pattern `{{[A-Z_]+}}` (uppercase letters and underscores only).
- A placeholder may be split across **any number** of consecutive runs within the same paragraph.
- The same placeholder may appear multiple times in the document.
- Replacement must preserve the text content of the first run in each paragraph (formatting preservation is best-effort).
- All keys present in the document are guaranteed to exist in `environment/data/data.json`.
- The script must handle documents with zero or more tables, zero or more sections, and headers/footers that may or may not contain placeholders.
