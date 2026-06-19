import duckdb
import sqlite3

# Step 1: Use DuckDB to read CSV, compute revenue rollup, and rank within category
con = duckdb.connect()

result = con.execute("""
    WITH revenue AS (
        SELECT
            category,
            product_id,
            ANY_VALUE(product_name) AS product_name,
            SUM(quantity * unit_price) AS total_revenue
        FROM read_csv_auto('../environment/data/sales.csv')
        GROUP BY category, product_id
    ),
    ranked AS (
        SELECT
            category,
            product_id,
            product_name,
            total_revenue,
            ROW_NUMBER() OVER (PARTITION BY category ORDER BY total_revenue DESC) AS revenue_rank
        FROM revenue
    )
    SELECT category, product_id, product_name, total_revenue, revenue_rank
    FROM ranked
    WHERE revenue_rank <= 3
    ORDER BY category ASC, revenue_rank ASC
""").fetchall()

con.close()

# Step 2: Write results to SQLite mart
mart = sqlite3.connect("mart.db")

mart.execute("DROP TABLE IF EXISTS top_products")
mart.execute("""
    CREATE TABLE top_products (
        category     TEXT,
        product_id   TEXT,
        product_name TEXT,
        total_revenue REAL,
        revenue_rank  INTEGER
    )
""")

mart.executemany(
    "INSERT INTO top_products (category, product_id, product_name, total_revenue, revenue_rank) "
    "VALUES (?, ?, ?, ?, ?)",
    result
)

mart.commit()
mart.close()

print(f"Wrote {len(result)} rows to mart.db::top_products")
