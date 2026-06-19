# Expand-Contract Schema Migration for Orders Table

## Problem Statement

You are given a DuckDB in-memory database with a legacy `orders` table that has a single `customer_name TEXT` column (plus an `order_id INTEGER PRIMARY KEY` column). Your task is to migrate this table to a normalized schema that splits `customer_name` into separate `first_name TEXT` and `last_name TEXT` columns, validate the migration, produce a JSON manifest, and verify the rollback path.

## Seed Data

The legacy table must be seeded with exactly **8 rows** using the following `(order_id, customer_name)` pairs:

| order_id | customer_name    |
|----------|------------------|
| 1        | Alice Smith      |
| 2        | Bob Jones        |
| 3        | Carol White      |
| 4        | David Brown      |
| 5        | Eve Davis        |
| 6        | Frank Miller     |
| 7        | Grace Wilson     |
| 8        | Henry Moore      |

## Migration Steps

1. **Expand**: Add `first_name TEXT` and `last_name TEXT` columns to the existing table without removing anything.
2. **Backfill**: Populate `first_name` and `last_name` by splitting `customer_name` on the first space character.
3. **Validate**: Before writing the manifest, verify:
   - Row count is still exactly 8.
   - `first_name` has 0 NULL values.
   - `last_name` has 0 NULL values.
4. **Contract**: Drop the legacy `customer_name` column.
5. **Emit manifest**: Write a file named `migration_manifest.json`.
6. **Rollback test**: Replay the down migration SQL from the manifest and verify the table returns to its original shape (only `order_id` and `customer_name` columns, with the original 8 rows intact).

## Output Format

The file `migration_manifest.json` must be a JSON object with a single top-level key `"orders"` whose value is an object with exactly two keys:

- `"up"`: a SQL string that, when executed against the legacy table, produces the normalized schema (adds `first_name`, `last_name`, backfills them, and drops `customer_name`).
- `"down"`: a SQL string that, when executed against the normalized table, restores the original schema (adds back `customer_name`, backfills it by concatenating `first_name || ' ' || last_name`, and drops `first_name` and `last_name`).

Both values must be non-empty strings.

## Validation Output

The solution must write to `validation_summary.json` a JSON object (one line or pretty-printed) with the following keys after the up migration completes:

- `"pre_migration_row_count"`: integer, row count before migration (must be 8).
- `"post_migration_row_count"`: integer, row count after migration (must be 8).
- `"first_name_null_count"`: integer, number of NULL `first_name` values after backfill (must be 0).
- `"last_name_null_count"`: integer, number of NULL `last_name` values after backfill (must be 0).
- `"rollback_row_count"`: integer, row count after the down migration is replayed (must be 8).
- `"rollback_columns"`: list of column names present after rollback (must contain exactly `"order_id"` and `"customer_name"` and nothing else).

## Constraints

- Use DuckDB (the `duckdb` Python package) for all database operations.
- The manifest file must be valid JSON.
- The `"up"` and `"down"` SQL strings in the manifest must each be executable as a single `con.execute()` call (they may contain multiple statements separated by semicolons, or you may use semicolons to chain them — the key requirement is that replaying each string against the appropriate table state produces the correct result).
- Do not use any external files as input; generate everything in-memory.
- Write only `migration_manifest.json` to disk; all other state lives in the DuckDB connection.

## Evaluation Output Contract

For benchmark verification, the textual result described above must be persisted as `validation_summary.json`. The solution may also print the same text for interactive use, but pytest must verify the durable file artifact.
