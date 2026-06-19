# Nested Table Report Generator

## Problem Statement

You must build a report generator that creates and populates a Word document (`.docx`) containing a two-level nested table structure.

## Document Structure

The output document `report.docx` must contain:

1. **An outer table** with exactly 2 rows and 1 column each (2 department rows).
2. **Each outer cell** must contain:
   - A department heading paragraph (plain text, e.g. `Department: Engineering` and `Department: Marketing`).
   - An **inner table** with exactly 2 rows and 2 columns.
     - Row 0 of the inner table: header cells with text `Name` and `Salary`.
     - Row 1 of the inner table: data cells whose content is populated by replacing placeholders.

## Placeholder Replacement

The inner table data cells must be built using **split-run placeholders** — that is, the placeholder text (e.g. `{{EMP_NAME}}`) must be deliberately split across at least two XML runs before replacement occurs. Your solution must correctly reassemble and replace these split placeholders.

Use the following data to populate the document:

| Department | EMP_NAME | EMP_SALARY |
|---|---|---|
| Engineering | Alice Johnson | 95000 |
| Marketing | Bob Smith | 72000 |

After replacement:
- The Engineering inner table row 1 must contain `Alice Johnson` and `95000`.
- The Marketing inner table row 1 must contain `Bob Smith` and `72000`.

## Output

Write the final populated document to `report.docx` in the current directory.

## Requirements

- No `{{...}}` placeholder fragments may remain anywhere in the document after processing.
- The nested table structure must be preserved (outer table cells each contain an inner table).
- The solution must handle placeholders that are split across multiple runs within the same paragraph.
- Department heading paragraphs must appear in the correct outer cells.
- The document must be a valid `.docx` file readable by python-docx.

## Constraints

- Do not use any external APIs or network access.
- All logic must be implemented in pure Python.
- The output file must be named exactly `report.docx`.