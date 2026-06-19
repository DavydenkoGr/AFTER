# Incremental ETL with Schema Drift

You are given 5 CSV batch files: `environment/data/batch_001.csv` ... `environment/data/batch_005.csv`.

Each batch contains user data, but the schema changes from batch to batch:
- columns may be renamed, added, or reordered;
- data formats may change.

## Task

1. Read all 5 batches.
2. Identify schema changes between consecutive batches.
3. Normalize all batches to a unified schema:
   - `user_id` — integer (int). If values contain a prefix (e.g., `"U-123"`), remove the prefix.
   - `name` — string.
   - `revenue` / `total_revenue` — a single column `revenue` (float).
   - `signup_date` — format `YYYY-MM-DD`. If the date is in `DD/MM/YYYY` format, convert it.
   - `discount_pct` — float (fraction: 0.15 = 15%). If the value is written as a string `"15%"`, convert it. For batches that lack this column, fill with `0.0`.
4. Merge all batches into a single dataset.

## Output Files

- `unified.parquet` — the merged dataset with a unified schema. Columns: `user_id`, `name`, `revenue`, `signup_date`, `discount_pct`.
- `schema_log.json` — list of detected schema changes. Format:
  ```json
  [
    {
      "batch": "batch_002.csv",
      "changes": [
        {"column": "revenue", "change_type": "renamed", "details": "revenue -> total_revenue"}
      ]
    }
  ]
  ```
- `etl_summary.json` — processing summary:
  ```json
  {
    "total_rows": 1000,
    "n_batches": 5,
    "schema_changes_detected": 4
  }
  ```
