"""DE-E1: Build analytical dataset with DuckDB."""
import duckdb
import json

# Connect to DuckDB
con = duckdb.connect()

# Read CSV files from ../environment/data/
con.execute("""
    CREATE TABLE users AS 
    SELECT * FROM read_csv_auto('../environment/data/users.csv')
""")

con.execute("""
    CREATE TABLE orders AS 
    SELECT * FROM read_csv_auto('../environment/data/orders.csv')
""")

con.execute("""
    CREATE TABLE products AS 
    SELECT * FROM read_csv_auto('../environment/data/products.csv')
""")

con.execute("""
    CREATE TABLE reviews AS 
    SELECT * FROM read_csv_auto('../environment/data/reviews.csv')
""")

# Build analytical dataset
query = """
    SELECT 
        u.*,
        o.order_id,
        o.product_id,
        o.amount,
        o.discount,
        o.status,
        CAST(o.created_at AS DATE) as created_at,
        p.product_name,
        p.category,
        p.price,
        r.review_id,
        r.rating,
        r.text,
        o.amount * (1 - o.discount / 100.0) as total_with_discount
    FROM users u
    LEFT JOIN orders o ON u.user_id = o.user_id
    JOIN products p ON o.product_id = p.product_id
    LEFT JOIN reviews r ON o.order_id = r.order_id
    WHERE o.status = 'completed'
"""

result = con.execute(query).fetchdf()

# Save analytics.csv
result.to_csv("analytics.csv", index=False)

# Compute summary statistics
n_rows = len(result)
n_users = int(result["user_id"].nunique())
total_revenue = round(float(result["total_with_discount"].sum()), 2)
avg_rating = round(float(result["rating"].dropna().mean()), 2)

summary = {
    "n_rows": n_rows,
    "n_users": n_users,
    "total_revenue": total_revenue,
    "avg_rating": avg_rating,
}

# Save summary.json
with open("summary.json", "w") as f:
    json.dump(summary, f, indent=2)

con.close()
print(f"DE-E1: analytics.csv and summary.json created successfully")
print(f"Summary: {summary}")