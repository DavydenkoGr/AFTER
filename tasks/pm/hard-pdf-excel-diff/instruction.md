You are helping an HR department identify differences between its old employee records and the current database. The company previously saved employee data as a backup in a PDF file (`employees_backup.pdf`). Since then, changes have been made to the current Excel file (`employees_current.xlsx`), but these changes were not documented.

## Inputs

- `environment/data/employees_backup.pdf` — older snapshot of the employee table.
- `environment/data/employees_current.xlsx` — current employee table.
- `environment/data/field_contract.json` — declares `id_field`, `numeric_fields`,
  `text_fields`, `sort_keys`, and `audit_required`. The contract reflects the
  actual column headers in both sources. Treat numeric fields as numbers and
  the remaining non-id fields as strings.

Both sources share the same columns: `ID, First, Last, Dept, Position, Salary, Years, Location, Score`.
`ID` is the join key (format `EMP` followed by 5 digits). Numeric fields are
`Salary`, `Years`, `Score`; the remaining non-id fields are text.

## Task

1. Extract the employee table from the PDF backup.
2. Read the current Excel sheet.
3. Compare row-by-row on `ID`. Identify:
   - employees present in the PDF but absent from the Excel sheet ("deleted"),
   - employees in both sources with at least one non-id field differing
     ("modified"). Report one entry per `(id, field)` mismatch.

## Outputs

Your CWD is already `<task_root>/output/`. Write both files as bare
filenames — never prepend `output/`.

### `diff_report.json`

```json
{
  "deleted_employees": ["EMP#####", "EMP#####"],
  "modified_employees": [
    {
      "id": "EMP#####",
      "field": "<column name from the source headers>",
      "old_value": <PDF value>,
      "new_value": <Excel value>
    }
  ]
}
```

- `deleted_employees`: sorted ascending by `ID`.
- `modified_employees`: sorted by `(id, field)` ascending. One object per
  changed cell. Numeric-field values must be JSON numbers; text-field values
  must be JSON strings.

### `diff_audit.json`

```json
{
  "pdf_rows": <int>,
  "excel_rows": <int>,
  "deleted_count": <int>,
  "modified_count": <int>,
  "numeric_fields": ["Salary", "Years", "Score"],
  "sort_keys": ["id", "field"]
}
```

- `pdf_rows` = number of data rows extracted from the PDF.
- `excel_rows` = number of rows read from the Excel sheet.
- `deleted_count` / `modified_count` must match the lengths in
  `diff_report.json`.
- `numeric_fields` and `sort_keys` echo the values from `field_contract.json`.

## Notes

- The PDF contains the older version; the Excel file contains the newer version.
- Format numeric values as integers when they have no fractional part, otherwise
  round to one decimal place.
- Treat NaN-equivalent values as equal.
