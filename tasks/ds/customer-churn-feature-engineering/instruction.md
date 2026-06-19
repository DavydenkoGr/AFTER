# Customer Churn Feature Store from Event Log

## Problem Statement

You are given a 12-month transaction event log (`environment/data/events.csv`) containing one row per transaction. Your goal is to engineer a comprehensive entity-level feature table suitable for churn prediction, then produce a chronological train/test split.

## Input Format

`environment/data/events.csv` — a CSV file with the following columns:
- `entity_id` — string identifier for the customer
- `ts` — ISO-8601 timestamp of the transaction
- `amount` — float, transaction amount

Rows may arrive in any order.

## Required Output Files

### 1. `entity_features.parquet`

One row per unique `entity_id`. Must contain **all** of the following columns (in any order):

**RFM + base aggregate features** (computed relative to a fixed snapshot = the maximum `ts` in the dataset):
- `entity_id` — customer identifier (must be a column, not only an index)
- `recency_days` — integer days since the customer's most recent transaction
- `frequency` — total number of transactions
- `monetary_sum` — total spend
- `monetary_mean` — mean transaction amount
- `amount_std` — standard deviation of transaction amounts (fill with `0.0` for single-transaction entities)
- `active_days` — number of distinct calendar days with at least one transaction

**Rolling window features** (counts and sums for the last 7, 30, and 90 days before the snapshot):
- `cnt_7d`, `sum_7d`
- `cnt_30d`, `sum_30d`
- `cnt_90d`, `sum_90d`

All rolling window columns must be filled with `0.0` for entities with no activity in that window.

**Lag features** (derived from each entity's ordered transaction history — no cross-entity leakage):
- `amount_lag1` — amount of the entity's second-to-last transaction (0.0 if fewer than 2 transactions)
- `amount_lag3` — amount of the entity's fourth-to-last transaction (0.0 if fewer than 4 transactions)
- `delta_secs` — seconds between the entity's last two transactions (0.0 if fewer than 2 transactions)

**Churn label**:
- `churn` — integer binary label: `1` if `recency_days > 30`, else `0`

### 2. `train.parquet` and `3. `test.parquet`

A chronological split of `entity_features.parquet`:
- Sort entities by their most recent transaction timestamp.
- The first 80% (by count, rounded down) go to `train.parquet`; the remaining 20% go to `test.parquet`.
- Both files must contain the same columns as `entity_features.parquet`.
- The split must be strictly chronological — no shuffling.

## Constraints

- Parse `ts` as datetime. Sort by `(entity_id, ts)` before any windowing or lag computation.
- Use the maximum `ts` in the dataset as the fixed snapshot reference for all recency and rolling window calculations.
- Standard deviation for single-transaction entities must be exactly `0.0` (not NaN).
- Lag features must be computed per entity (no leakage across entity boundaries).
- `entity_id` must appear as a regular column in all output parquet files.
- The number of rows in `entity_features.parquet` must equal the number of unique `entity_id` values in `environment/data/events.csv`.
- `train.parquet` row count + `test.parquet` row count must equal `entity_features.parquet` row count.
