# Kafka Consumer Lag Anomaly Detector

## Problem Statement

You are given a CSV file `environment/data/consumer_lag.csv` containing time-series samples of Kafka consumer lag, recorded once per minute. Each row represents one observation for a specific consumer group and partition. Your task is to produce a summary Parquet file `lag_summary.parquet` that enables a monitoring dashboard to detect anomalous partitions and understand whether lag distributions differ across consumer groups.

## Input Format

File: `environment/data/consumer_lag.csv`

Columns:
- `timestamp` — ISO-8601 datetime string (minute-level resolution)
- `consumer_group` — string identifier (at least 3 distinct groups present)
- `partition` — integer partition ID
- `lag` — non-negative integer representing the consumer lag in messages

The file contains multiple consumer groups. One or more groups have been injected with elevated lag values.

## Required Processing

1. **Normality check**: For each consumer group, collect all lag values and run a normality test. Record whether the group's lag distribution is considered normal.

2. **Per-partition statistics**: For each `(consumer_group, partition)` pair, compute:
   - Mean lag
   - Median lag
   - Interquartile range (IQR) of lag
   - 95% confidence interval for the mean: use the parametric approach if the group passes normality, otherwise use a non-parametric bootstrap fallback
   - A boolean `outlier_flag` that is `True` when the CI lower bound exceeds 500

3. **Cross-group test**: Treat each consumer group's full collection of lag values as one sample. Run a non-parametric test to determine whether the lag distributions differ significantly across the 3+ groups. Compute the corresponding rank-based effect size (eta-squared). Record the test statistic, p-value, and eta-squared.

4. **Output**: Write `lag_summary.parquet` containing one row per `(consumer_group, partition)` pair with all computed columns, plus a JSON sidecar file `kw_result.json` containing the cross-group test statistic, p-value, and eta-squared.

## Output Format

### `lag_summary.parquet`

Must contain at least these columns (exact names matter):
- `consumer_group` (string)
- `partition` (int)
- `mean_lag` (float)
- `median_lag` (float)
- `iqr_lag` (float)
- `ci_lower` (float)
- `ci_upper` (float)
- `outlier_flag` (bool)
- `normality_passed` (bool) — whether the group passed the normality test

### `kw_result.json`

```json
{
  "statistic": <float>,
  "p_value": <float>,
  "eta_squared": <float>
}
```

## Constraints

- The normality test must be applied at the consumer-group level (all lag values for that group pooled together), not per-partition.
- The 95% CI must use the parametric t-interval method when normality passes, and a bootstrap method otherwise.
- The cross-group test must be non-parametric (appropriate for 3+ independent groups).
- Eta-squared must be computed from the test statistic and total sample size using the standard rank-based formula.
- All numeric outputs must be finite (no NaN or Inf in the Parquet file).
- The solution must run without network access and use only standard scientific Python libraries.
