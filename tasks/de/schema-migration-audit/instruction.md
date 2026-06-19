# Schema Migration Audit Workbook with Missing-Cell Recovery

## Problem Statement

You are given an Excel workbook (`environment/data/schema_migration_template.xlsx`) that tracks database schema migration steps. The workbook contains a single sheet with the following columns:

| Column | Header | Description |
|--------|--------|-------------|
| A | step_id | Integer identifier for the migration step |
| B | table_name | Name of the database table being migrated |
| C | old_type | Original column data type |
| D | new_type | Target column data type |
| E | row_count | Number of rows in the table |
| F | estimated_duration | Estimated migration duration in seconds |

Row 1 contains headers. Row 2 contains a fixed-rate assumption: the value in cell `F2` is a numeric constant (seconds per row) used as the rate for all duration estimates.

Starting from row 3, each data row represents one migration step. Some cells in column F (estimated_duration) contain the placeholder string `'???'` instead of a formula. Other cells in column F already contain valid formulas.

## Your Task

1. Open the workbook and scan **all cells** to locate every cell whose value is exactly `'???'`.
2. For each such cell in column F (estimated_duration), replace the `'???'` placeholder with a **formula** that computes the estimated duration by multiplying the row's `row_count` value (column E, same row) by the fixed rate in cell `F2`. The formula must use an **absolute reference** to `F2` and a **relative reference** to the row's column E cell.
3. Apply the number format `'0.00'` to every repaired cell.
4. Save the repaired workbook as `schema_migration_template.xlsx`.
5. After saving, reopen the file and verify that **no cell** in the workbook contains the value `'???'`, and that every repaired cell contains a formula string (starts with `=`).

## Input Format

- File: `environment/data/schema_migration_template.xlsx`
- Single worksheet
- Row 1: column headers
- Row 2: rate assumption row — column F holds a numeric rate (seconds per row)
- Rows 3+: migration step data; column F cells are either formulas or `'???'`

## Output Format

- Save `schema_migration_template.xlsx` with the repaired workbook
- All `'???'` placeholders in column F replaced with formulas referencing `$F$2` and the row's column E cell
- Repaired cells formatted with number format `'0.00'`
- No `'???'` values anywhere in the saved workbook

## Constraints

- Do **not** hardcode numeric values into the repaired cells — they must be formula strings
- Do **not** alter any cell that already contains a valid formula or a numeric value
- The fixed rate cell is always `F2`
- The workbook has exactly one sheet
- There are between 1 and 20 data rows (rows 3 onward)
