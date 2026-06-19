# Feature Engineering Pipeline: Running Revenue and Period-over-Period Growth

## Problem Statement

You are given a time-series sales dataset containing daily revenue records per store. Your task is to compute several engineered features for each record and output them as a CSV file ready for model training.

## Input

**File**: `environment/data/store_sales.csv`

Columns:
- `store_id` (string): identifier for the store
- `sale_date` (date string, format `YYYY-MM-DD`): the date of the record
- `daily_revenue` (float): revenue earned on that day

The file contains multiple stores, each with a contiguous sequence of daily records spanning at least several weeks.

## Output

**File**: `features.csv`

The output must contain one row per input row, with the following columns (in this order):

1. `store_id` — same as input
2. `sale_date` — same as input
3. `daily_revenue` — same as input
4. `ma7_revenue` — 7-day moving average of `daily_revenue` for that store, computed over the current row and the 6 preceding rows (ordered by date within the store). For rows where fewer than 7 prior days exist, compute the average over available rows.
5. `ytd_revenue` — cumulative sum of `daily_revenue` from the start of the data for that store up to and including the current row (ordered by date). This is a running total from the first available record, not reset per calendar year.
6. `wow_delta` — week-over-week delta: the difference between the current row's `daily_revenue` and the `daily_revenue` exactly 7 rows prior (by date order within the store). Rows where no 7th-prior record exists should have this column set to `NULL` (represented as an empty string in CSV).

## Constraints

- Output rows must be sorted by `store_id` ascending, then `sale_date` ascending.
- Numeric columns must be rounded to 4 decimal places.
- The `wow_delta` column must be empty (not `0`) for rows where the 7-prior record does not exist.
- Do not include any extra columns beyond the six listed above.
- The solution must use an embedded analytical SQL engine to perform all window computations via SQL window functions before exporting to CSV.
