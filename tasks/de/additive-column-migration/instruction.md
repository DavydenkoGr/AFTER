# Additive Column Migration with Backfill Validation on a DuckDB Events Table

## Problem Statement

You are given a DuckDB database file `environment/data/events.db` containing a table `events` with the following schema:

```
event_id   INTEGER  PRIMARY KEY
user_id    INTEGER  NOT NULL
event_type VARCHAR(32) NOT NULL
created_at TIMESTAMP NOT NULL
```

The table is pre-seeded with rows where `event_type` is one of: `'click'`, `'view'`, `'purchase'`, `'signup'`, `'logout'`.

You must perform an **additive migration** that extends the table with two new columns, backfills them, validates the result, and produces a rollback script.

## Required Steps

### 1. Up Migration
Add two new columns to the `events` table:
- `event_category VARCHAR(32)` — derived from `event_type` using the mapping:
  - `'click'` → `'interaction'`
  - `'view'` → `'interaction'`
  - `'purchase'` → `'transaction'`
  - `'signup'` → `'lifecycle'`
  - `'logout'` → `'lifecycle'`
- `processed_at TIMESTAMP` — set to `created_at` for all existing (historical) rows

### 2. Backfill
Update all existing rows so that:
- `event_category` is populated according to the mapping above
- `processed_at` equals `created_at` for every row

The backfill must be performed in batches of at most **100 rows** at a time (by `event_id` range).

### 3. Validation
After backfill, verify:
- The total row count is unchanged from before the migration
- `event_category` has zero NULL values
- `processed_at` has zero NULL values
- At least one sample row for each `event_type` has the correct `event_category`

If any validation fails, raise an exception with a descriptive message.

### 4. Down Migration Script
Create a SQL rollback script named `down_migration.sql` that, when executed, removes both new columns and restores the table's original schema.

Also demonstrate the rollback works: apply the down migration to the database and assert the table schema returns to the original four columns (`event_id`, `user_id`, `event_type`, `created_at`).

## Output Files

- `events.db` — an output copy of the DuckDB database file used by the migration
- `down_migration.sql` — SQL script containing the rollback statements
- `migration_report.json` — a JSON report with the following keys:
  - `rows_before` (int): row count before migration
  - `rows_after` (int): row count after migration
  - `null_event_category` (int): NULL count in `event_category` after backfill (must be 0)
  - `null_processed_at` (int): NULL count in `processed_at` after backfill (must be 0)
  - `category_samples` (object): mapping of each `event_type` to its `event_category` as found in the table
  - `rollback_applied` (bool): whether the down migration was successfully applied
  - `columns_after_rollback` (list of str): column names present after rollback

## Constraints

- Use DuckDB (the `duckdb` Python package) for all database operations
- Read `environment/data/events.db` as the immutable input database and perform the migration on `events.db`.
- Batch size for backfill must be exactly 100 rows per batch
- The down migration script must contain only SQL (no Python)
- All validations must pass before writing the report
- The `columns_after_rollback` list must contain exactly the original four column names and no others
