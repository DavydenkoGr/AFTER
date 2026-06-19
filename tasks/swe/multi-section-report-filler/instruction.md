# Multi-Section Report Template Filler

## Problem Statement

You must implement a function `fill_report(template_path, sections_data, output_path)` that fills placeholders in a multi-section Word document template. Each section of the document has its own independent header and footer containing placeholders of the form `{{PLACEHOLDER_NAME}}`. The function must replace these placeholders using per-section data dictionaries.

## Task

Write a script `solution.py` that:

1. Defines `fill_report(template_path, sections_data, output_path)` with the following behavior:
   - Opens the Word document at `template_path`
   - Iterates over the document's sections in order
   - For each section at index `i`, uses `sections_data[i]` (a dict) to replace placeholders in that section's header and footer paragraphs
   - A placeholder is a string of the form `{{KEY}}` where `KEY` matches a key in the section's data dict
   - Saves the modified document to `output_path`

2. When run as a script (`python solution.py`), calls `fill_report` with:
   - `template_path = 'environment/data/template.docx'`
   - `output_path = 'output.docx'`
   - `sections_data` as defined below

## sections_data

Use the following list of dicts (one per section, in order):

```python
sections_data = [
    {"SECTION_TITLE": "Introduction", "PAGE_AUTHOR": "Alice", "DEPT": "Research"},
    {"SECTION_TITLE": "Methodology", "PAGE_AUTHOR": "Bob",   "DEPT": "Engineering"},
    {"SECTION_TITLE": "Results",     "PAGE_AUTHOR": "Carol", "DEPT": "Analytics"},
]
```

## Input Format

- `environment/data/template.docx`: A provided Word document with exactly 3 sections. Each section's header contains the text `{{SECTION_TITLE}} - {{DEPT}}` and each section's footer contains `Author: {{PAGE_AUTHOR}}`.

## Output Format

- `output.docx`: A Word document identical in structure to the template, but with all `{{...}}` placeholders replaced by the corresponding values from `sections_data`.
  - Section 1 header: `Introduction - Research`, footer: `Author: Alice`
  - Section 2 header: `Methodology - Engineering`, footer: `Author: Bob`
  - Section 3 header: `Results - Analytics`, footer: `Author: Carol`

## Constraints

- Placeholder replacement must be applied independently per section using that section's data dict.
- Placeholders that appear only in headers/footers (not in the main body) must still be replaced correctly.
- The solution must handle placeholders that may be split across multiple XML runs within a paragraph (use paragraph-level text reconstruction).
- Do not alter the main body text of the document.
- The output file must be a valid `.docx` file readable by python-docx.
