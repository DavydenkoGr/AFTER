# Running Revenue Reconciliation Report

## Problem Statement

You are given two Parquet files containing financial data. Your task is to build a reconciliation pipeline that:

1. Computes a **running (cumulative) revenue** per region, ordered by date.
2. **Pivots** the results so that each calendar quarter (`Q1`, `Q2`, `Q3`, `Q4`) becomes its own column, showing the total revenue for that region in that quarter.
3. **Flags discrepancies** by comparing actual daily totals against expected daily totals, identifying rows where the expected total is missing or where the absolute difference exceeds a threshold of **50.0**.
4. Writes the final reconciliation report to a Parquet file named `reconciliation_report.parquet`.

## Input Files

### `environment/data/transactions.parquet`

Contains raw transaction events with the following columns:

| Column | Type | Description |
|---|---|---|
| `transaction_id` | string | Unique identifier for each transaction |
| `region` | string | Geographic region (e.g., `"North"`, `"South"`, `"East"`, `"West"`) |
| `date` | date | Date of the transaction |
| `revenue` | float | Revenue amount for this transaction |

### `environment/data/expected_daily_totals.parquet`

Contains the expected total revenue per region per day:

| Column | Type | Description |
|---|---|---|
| `region` | string | Geographic region |
| `date` | date | Date |
| `expected_total` | float | Expected total revenue for that region on that date |

## Output File

### `reconciliation_report.parquet`

A Parquet file where each row represents a unique `(region, date)` combination. It must contain **exactly** the following columns:

| Column | Type | Description |
|---|---|---|
| `region` | string | Geographic region |
| `date` | date | Date |
| `daily_revenue` | float | Sum of all transaction revenues for this region on this date |
| `running_revenue` | float | Cumulative revenue for this region up to and including this date |
| `Q1` | float | Total revenue for this region in Q1 (Jan–Mar) of the data year |
| `Q2` | float | Total revenue for this region in Q2 (Apr–Jun) |
| `Q3` | float | Total revenue for this region in Q3 (Jul–Sep) |
| `Q4` | float | Total revenue for this region in Q4 (Oct–Dec) |
| `expected_total` | float or null | The expected daily total from the reference file (null if no match) |
| `discrepancy` | float or null | `daily_revenue - expected_total` (null if `expected_total` is null) |
| `is_flagged` | boolean | `true` if `expected_total` is null **or** `abs(discrepancy) > 50.0`, otherwise `false` |

Rows must be sorted by `region` ascending, then `date` ascending.

## Constraints

- The pipeline must handle regions and dates present in `environment/data/transactions.parquet` but absent from `environment/data/expected_daily_totals.parquet` (these rows must have `expected_total = null` and `is_flagged = true`).
- The running revenue must reset per region (i.e., each region has its own independent cumulative sum).
- Quarter columns must reflect the total revenue for the entire quarter for that region, not just the running total up to the current date.
- All monetary values should be rounded to 2 decimal places in the output.
