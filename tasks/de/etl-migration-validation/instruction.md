# Before/After ETL Migration Paired Validation Report

## Problem Statement

After migrating a data pipeline from a legacy SQL engine to a new Spark-based engine, you need to verify that both systems produce statistically equivalent numeric outputs for the same set of input records. You are given two arrays of numeric values — one from the legacy system and one from the new system — representing row-level metric outputs for the same N records processed by both pipelines.

Your task is to build a reconciliation script that:

1. Computes the element-wise difference array (`diff = legacy - new`).
2. Runs a normality check on the difference array to decide which paired statistical test to use:
   - If the differences are approximately normal (normality test p-value > 0.05), use the parametric paired test.
   - Otherwise, use the non-parametric paired test.
3. Runs the chosen paired test on the two arrays.
4. Computes the standardized paired effect size (mean of differences divided by the standard deviation of differences, using sample standard deviation).
5. Sets an `equivalent` flag to `true` if and only if **both** of the following hold:
   - The paired test p-value is greater than 0.05 (fail to reject equivalence).
   - The absolute value of the effect size is less than 0.2 (negligible effect).
6. Writes a JSON reconciliation report to `reconciliation_report.json`.

## Input

No input files are required. The script must generate its own deterministic paired arrays internally using a fixed random seed. Specifically:
- Generate `N = 200` paired observations.
- The legacy array: random normal values with mean 100 and standard deviation 5 (seed 42).
- The new array: legacy array plus a small perturbation — independent normal noise with mean 0.05 and standard deviation 0.1 (same seed continuation).

## Output Format

Write a file named `reconciliation_report.json` containing a JSON object with **exactly** the following top-level keys:

| Key | Type | Description |
|---|---|---|  
| `n_pairs` | integer | Number of paired observations |
| `mean_diff` | float | Mean of the difference array (legacy minus new) |
| `sd_diff` | float | Sample standard deviation of the difference array |
| `normality_test` | string | Name of the normality test used on differences: either `"shapiro"` |
| `normality_p` | float | p-value from the normality test |
| `paired_test` | string | Name of the paired test chosen: either `"ttest_rel"` or `"wilcoxon"` |
| `test_statistic` | float | Test statistic from the chosen paired test |
| `p_value` | float | p-value from the chosen paired test |
| `cohens_dz` | float | Standardized paired effect size |
| `effect_magnitude` | string | One of `"negligible"`, `"small"`, `"medium"`, or `"large"` based on absolute value of cohens_dz: <0.2, <0.5, <0.8, >=0.8 |
| `equivalent` | boolean | `true` if p_value > 0.05 AND abs(cohens_dz) < 0.2, else `false` |

## Constraints

- The JSON report must contain **exactly** these 11 keys, no more, no fewer.
- All float values must be standard JSON floats (not NaN or Infinity).
- The script must be fully self-contained and deterministic (same output every run).
- Do not read any external files; generate all data internally.
