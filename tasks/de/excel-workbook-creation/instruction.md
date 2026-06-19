# Partitioned Pipeline Metrics Workbook with Named Ranges

## Problem Statement

You are given a JSON configuration file (`environment/data/pipeline_metrics.json`) describing daily pipeline run metrics for multiple data partitions. Your task is to produce a multi-sheet Excel workbook (`pipeline_metrics.xlsx`) that organizes the data, registers named ranges, and provides a cross-partition aggregation dashboard.

## Input Format

`environment/data/pipeline_metrics.json` contains a top-level object with a `"partitions"` key. Each partition entry has:
- `"name"`: a string identifier for the partition (e.g., `"alpha"`, `"beta"`).
- `"runs"`: a list of daily run records, each with:
  - `"date"`: ISO date string (`"YYYY-MM-DD"`).
  - `"rows_processed"`: integer count of rows processed.
  - `"duration_sec"`: numeric duration in seconds.
  - `"error_count"`: integer error count.

## Output Format

Produce `pipeline_metrics.xlsx` with the following structure:

### Partition Sheets

For each partition, create a sheet named after the partition. Each sheet must have:
- **Row 1**: Headers — `Date`, `Rows Processed`, `Duration (sec)`, `Error Count`.
- **Rows 2+**: One row per run record in the order given.
- The data in columns B, C, D (rows 2 through last row) must be numeric.

### Named Ranges

Register the following named ranges in the workbook's defined names registry (accessible when the file is reopened):
- For each partition, register **three** named ranges:
  - `<PARTITION>_rows` — pointing at the `Rows Processed` column data range (column B, rows 2 through last data row) on that partition's sheet.
  - `<PARTITION>_duration` — pointing at the `Duration (sec)` column data range (column C, rows 2 through last data row).
  - `<PARTITION>_errors` — pointing at the `Error Count` column data range (column D, rows 2 through last data row).
- Named range names use the partition name in **uppercase** followed by the suffix (e.g., partition `"alpha"` → `ALPHA_rows`, `ALPHA_duration`, `ALPHA_errors`).

### Dashboard Sheet

Create a sheet named `Dashboard` as the **first** sheet in the workbook. It must contain:
- **Row 1**: Headers — `Partition`, `Total Rows`, `Avg Duration (sec)`, `Total Errors`.
- **One row per partition** (rows 2+): 
  - Column A: partition name (plain text).
  - Column B: a `SUM` formula referencing the partition's `_rows` named range.
  - Column C: an `AVERAGE` formula referencing the partition's `_duration` named range.
  - Column D: a `SUM` formula referencing the partition's `_errors` named range.
- **A summary row** after all partition rows:
  - Column A: the text `"TOTAL"`.
  - Column B: a `SUM` formula over all partition rows in column B of the Dashboard.
  - Column C: an `AVERAGE` formula over all partition rows in column C of the Dashboard.
  - Column D: a `SUM` formula over all partition rows in column D of the Dashboard.

## Constraints

- The workbook must be saved as `pipeline_metrics.xlsx`.
- When the saved file is reopened, all named ranges must be present in the workbook's defined names registry.
- Dashboard formulas must be stored as formula strings (not pre-computed values).
- Partition sheet names must exactly match the partition `"name"` field from the JSON.
- The `Dashboard` sheet must be the first sheet (index 0) in the workbook.
- Named range names are case-sensitive and must follow the `<UPPERCASE_PARTITION>_rows`, `<UPPERCASE_PARTITION>_duration`, `<UPPERCASE_PARTITION>_errors` pattern exactly.
