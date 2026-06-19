# Employee Report Generator with Redacted PDF Archive

## Problem Statement

You are given an Excel roster file and a Word report template. Your task is to:

1. Read employee data from the Excel file.
2. Generate a filled Word report for each employee by replacing template placeholders.
3. Generate a PDF for each employee that contains their report data.
4. Apply true redaction (not just visual overlay) to each PDF, blacking out salary figures and full employee names so those strings are completely absent from the PDF text layer.
5. Save all outputs with the specified filenames.

## Input Files

All input files are provided:

### `environment/data/employee_roster.xlsx`

An Excel workbook with a sheet named `Employees`. Columns (starting at row 1 as header):
- Column A: `Name` — full employee name (string)
- Column B: `Department` — department name (string)
- Column C: `Salary` — annual salary (numeric)
- Column D: `HireDate` — hire date (string or date)

Data rows begin at row 2. There are at least 4 employees.

### `environment/data/report_template.docx`

A Word document containing paragraphs with the following placeholder tokens, which may be split across multiple XML runs:
- `{{EMPLOYEE_NAME}}`
- `{{DEPARTMENT}}`
- `{{SALARY}}`
- `{{HIRE_DATE}}`

## Output Files

Write all outputs:

### Per-employee Word documents

For each employee with name `<Name>` (spaces replaced with underscores), produce:
```
<Name_underscored>_report.docx
```
Example: `Alice_Johnson_report.docx`

The document must have all four placeholders replaced with the employee's actual values from the Excel file. The salary must appear as a plain number (e.g. `75000` or `75000.0`). No placeholder tokens (`{{...}}`) may remain in the document.

### Per-employee PDF files

For each employee, produce:
```
<Name_underscored>_report.pdf
```
Example: `Alice_Johnson_report.pdf`

The PDF must:
- Contain the employee's department name in its text layer (extractable by a PDF text extraction library).
- Have the employee's full name **completely absent** from the extractable text layer (true redaction applied).
- Have the salary figure **completely absent** from the extractable text layer (true redaction applied).
- Use true content-stream redaction (not a visual rectangle drawn on top). After redaction, re-extracting text must confirm the sensitive strings are gone.

### `summary.txt`

A plain-text file listing one line per employee in the format:
```
<Name>|<Department>|<Salary>|<HireDate>
```
Lines must be in the same order as rows in the Excel file.

## Constraints

- Placeholder replacement must handle placeholders split across multiple Word XML runs.
- PDF redaction must use true annotation-based redaction that rewrites the content stream, not a painted rectangle.
- The salary value written into the Word document and PDF must match the numeric value from the Excel cell (formatted as a number, not currency symbol).
- Department names must survive in the PDF text layer after redaction.
- All output filenames use underscores instead of spaces in employee names.
- Do not leave any `{{...}}` placeholder tokens in any output Word document.
