# Top-N Products Per Category ETL into SQLite Mart

## Problem Statement

You are given a sales CSV file. Your job is to build an ETL pipeline that:

1. Reads the provided `environment/data/sales.csv` input file.
2. Computes **total revenue** (sum of `quantity * unit_price`) for each `(category, product_id)` pair.
3. Ranks products within each category by total revenue (highest first), assigning rank 1 to the top earner.
4. Keeps only the **top 3 products per category** (rank ≤ 3). If fewer than 3 products exist in a category, keep all of them.
5. Writes the ranked results into a SQLite database file named `mart.db`, in a table called `top_products`.

## Input Format

`environment/data/sales.csv` — comma-separated, with a header row and the following columns:

| Column | Type | Description |
|---|---|---|
| `sale_id` | integer | Unique sale identifier |
| `category` | string | Product category name |
| `product_id` | string | Product identifier |
| `product_name` | string | Human-readable product name |
| `quantity` | integer | Units sold in this transaction |
| `unit_price` | float | Price per unit |

There may be multiple rows for the same `(category, product_id)` pair.

## Output Format

A SQLite database file `mart.db` containing a table `top_products` with **exactly** these columns:

| Column | Type | Description |
|---|---|---|
| `category` | text | Category name |
| `product_id` | text | Product identifier |
| `product_name` | text | Product name |
| `total_revenue` | real | Sum of quantity × unit_price across all rows for this product |
| `revenue_rank` | integer | Rank within category (1 = highest revenue) |

Rows must be ordered by `category` ascending, then `revenue_rank` ascending.

## Constraints

- Each category has at most 3 rows in `top_products`.
- `revenue_rank` values within a category are consecutive integers starting at 1.
- `total_revenue` values must be accurate to at least 2 decimal places.
- The `top_products` table must be recreated (dropped and re-created) each time the script runs.
- No external libraries beyond Python's standard library and `duckdb` are permitted for the analytical step; use `sqlite3` (stdlib) to write `mart.db`.
