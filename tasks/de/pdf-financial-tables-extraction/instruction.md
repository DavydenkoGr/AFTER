# Extract and Load PDF Financial Tables into DuckDB

## Problem Statement

You are given a multi-page PDF file named `environment/data/financial_report.pdf` containing quarterly revenue tables. Each page of the PDF repeats the table header row (a common pattern in paginated reports). Your task is to:

1. Extract all tables from every page of the PDF.
2. Deduplicate repeated header rows that appear at the top of each page's table.
3. Strip any empty or footnote rows (rows where all meaningful cells are empty or contain only whitespace/symbols).
4. Cast the numeric columns (`Q1`, `Q2`, `Q3`, `Q4`, `Annual Total`) from strings to floating-point numbers.
5. Load the cleaned data into a DuckDB database file named `financial_data.duckdb`, in a table called `quarterly_revenue`.
6. Write a summary CSV file named `summary.csv` containing the total (sum) of each numeric column across all rows.

## Input

- `environment/data/financial_report.pdf`: A PDF file with exactly 3 pages. Each page contains a table with columns: `Company`, `Q1`, `Q2`, `Q3`, `Q4`, `Annual Total`. The header row is repeated on every page. There are 5 data rows per page (15 total unique data rows across the file). Some pages may include a trailing empty row or a footnote row (a row whose first cell starts with `*` or is entirely blank).

## Output

### `financial_data.duckdb`
- A DuckDB database containing a table `quarterly_revenue` with columns:
  - `Company` (VARCHAR)
  - `Q1` (DOUBLE)
  - `Q2` (DOUBLE)
  - `Q3` (DOUBLE)
  - `Q4` (DOUBLE)
  - `Annual Total` (DOUBLE)
- The table must contain exactly **15 rows** (one per unique data row, with headers and junk rows removed).

### `summary.csv`
- A CSV file with a single data row (plus header) containing the column-wise sums of `Q1`, `Q2`, `Q3`, `Q4`, and `Annual Total` across all 15 rows.
- Columns: `Q1`, `Q2`, `Q3`, `Q4`, `Annual Total`
- Values must be rounded to 2 decimal places.

## Constraints

- The PDF must be parsed using a layout-aware table extraction approach (not raw text parsing).
- Repeated header rows must be detected by comparing each extracted row to the known header and dropped.
- Empty rows and footnote rows (first cell is blank or starts with `*`) must be removed before loading.
- Numeric columns must be cast to floating-point; non-castable values must be treated as invalid and the row dropped.
- The DuckDB table schema must use appropriate numeric types for the five numeric columns.
