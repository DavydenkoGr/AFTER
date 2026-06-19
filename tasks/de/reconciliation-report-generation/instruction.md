# SCD Type-2 Backfill Reconciliation Report

## Problem Statement

A data engineering team has migrated a customer dimension table from a legacy source system to a new system. Both systems produce SCD Type-2 snapshots with numeric attributes. You must build a reconciliation script that statistically tests whether the two sources produce equivalent distributions for each numeric column, then writes a structured report so analysts can sign off on the migration.

## What Your Script Must Do

1. **Synthesize two DataFrames** representing the legacy and migrated snapshots. Use a fixed random seed for reproducibility. The DataFrames must have the following numeric columns:
   - `account_balance` — identical distributions in both sources (no discrepancy)
   - `credit_score` — slightly shifted mean in the migrated source (small discrepancy)
   - `annual_income` — heavily right-skewed in both sources
   - `days_since_last_txn` — different variance between sources
   - `loyalty_points` — large mean shift between sources (large discrepancy)

   Each DataFrame must have **500 rows**.

2. **For each numeric column**, apply the following decision tree:
   - Run a normality test on each group. If **both** groups pass normality (p > 0.05), take the parametric path; otherwise take the non-parametric path.
   - **Parametric path**: Test for equal variances. If variances are equal (p > 0.05 from the variance test), use a pooled two-sample t-test; otherwise use Welch's t-test. Compute Cohen's d as the effect size.
   - **Non-parametric path**: Use the appropriate two-sample rank-based test with a two-sided alternative. Compute Cliff's delta as the effect size using the formula from the statistics reference.
   - Record the test used (`"ttest_pooled"`, `"ttest_welch"`, or `"mannwhitneyu"`), the test statistic, the raw p-value, the effect size, and the effect size name (`"cohens_d"` or `"cliffs_delta"`).

3. **Write a Parquet file** named `reconciliation_report.parquet` using pyarrow. The file must have exactly these columns (in any order):
   - `column_name` (string)
   - `test_used` (string)
   - `test_statistic` (float64)
   - `p_value` (float64)
   - `effect_size` (float64)
   - `effect_size_name` (string)
   - `significant` (bool) — True if raw p_value < 0.05

   The report must contain exactly **5 rows**, one per numeric column.

## Constraints

- Use a fixed random seed of **42** for all random data generation.
- Normality is assessed per group using the test appropriate for the sample sizes involved (n = 500 per group).
- The variance equality test must be the robust variant (not the one that assumes normality).
- All p-values are raw (uncorrected).
- The Parquet file must be readable by `pyarrow.parquet.read_table`.
- Do not read any external input files; all data is synthesized inside the script.
