# Transaction Velocity Anomaly Report

## Problem Statement

You are given a card transaction log and must produce a velocity anomaly report identifying high-risk cards based on their recent transaction frequency.

## Input

**File**: `environment/data/card_transactions.csv`

Columns:
- `card_id` — unique card identifier (string)
- `ts` — transaction timestamp (ISO 8601 datetime string)
- `amount` — transaction amount (float)
- `merchant_category` — merchant category label (string)

The file may contain many rows per card and is not guaranteed to be sorted.

## Processing Requirements

1. **Parse and sort** the transaction log by `(card_id, ts)` before any aggregation.

2. **Compute rolling-window velocity features** per card using a fixed reference date (the maximum `ts` in the dataset). For each card compute:
   - `cnt_7d` — number of transactions in the last 7 days relative to the reference date
   - `sum_7d` — total amount in the last 7 days
   - `cnt_30d` — number of transactions in the last 30 days
   - `sum_30d` — total amount in the last 30 days

   Fill any missing values (cards with no transactions in a window) with `0.0`.

3. **Flag high-risk cards**: a card is `high_risk` if its `cnt_7d` exceeds the 95th percentile of `cnt_7d` across all cards. Add a boolean column `high_risk` to the per-card feature table.

4. **Save the per-card feature table** to `card_features.csv` (one row per card, columns: `card_id`, `cnt_7d`, `sum_7d`, `cnt_30d`, `sum_30d`, `high_risk`).

5. **Generate a bar chart** (`velocity_chart.png`) showing the count of high-risk cards grouped by their most frequent `merchant_category`. Only include cards flagged as `high_risk`. The x-axis should be merchant category, the y-axis should be the count of high-risk cards, and the chart title should be `"High-Risk Cards by Merchant Category"`.

   To determine each card's merchant category, use the category that appears most often in that card's transactions (break ties alphabetically).

6. **Write a Markdown report** to `velocity_report.md` containing:
   - A top-level heading: `# Transaction Velocity Anomaly Report`
   - An embedded image reference to `velocity_chart.png`
   - A summary statistics table in Markdown table format with the following rows (label | value):
     - `Total Cards` — total number of unique cards
     - `High-Risk Cards` — number of cards flagged as high-risk
     - `95th Pct cnt_7d Threshold` — the threshold value used (rounded to 2 decimal places)
     - `Mean cnt_7d` — mean of `cnt_7d` across all cards (rounded to 2 decimal places)
     - `Mean sum_7d` — mean of `sum_7d` across all cards (rounded to 2 decimal places)

## Output Files

| File | Description |
|---|---|
| `card_features.csv` | Per-card velocity features and high-risk flag |
| `velocity_chart.png` | Bar chart of high-risk cards by merchant category |
| `velocity_report.md` | Markdown report with chart and summary table |

## Constraints

- Use the dataset's own maximum timestamp as the reference date (do not use the current wall-clock time).
- The 95th percentile is computed with `numpy.percentile` (or equivalent) at `q=95`.
- All numeric values in the summary table must be rounded to exactly 2 decimal places.
- The Markdown table must use `|` delimiters and have a header separator row.
- The chart image file must be a valid PNG.
