import duckdb
import pandas as pd

con = duckdb.connect()

query = """
WITH base AS (
    SELECT
        store_id,
        CAST(sale_date AS DATE) AS sale_date,
        CAST(daily_revenue AS DOUBLE) AS daily_revenue
    FROM read_csv('../environment/data/store_sales.csv', header=true, auto_detect=true)
),
features AS (
    SELECT
        store_id,
        sale_date,
        daily_revenue,
        ROUND(
            SUM(daily_revenue) OVER (
                PARTITION BY store_id
                ORDER BY sale_date
                ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
            ) /
            COUNT(daily_revenue) OVER (
                PARTITION BY store_id
                ORDER BY sale_date
                ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
            ),
            4
        ) AS ma7_revenue,
        ROUND(
            SUM(daily_revenue) OVER (
                PARTITION BY store_id
                ORDER BY sale_date
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            ),
            4
        ) AS ytd_revenue,
        ROUND(
            daily_revenue - LAG(daily_revenue, 7) OVER (
                PARTITION BY store_id
                ORDER BY sale_date
            ),
            4
        ) AS wow_delta
    FROM base
)
SELECT
    store_id,
    sale_date,
    daily_revenue,
    ma7_revenue,
    ytd_revenue,
    wow_delta
FROM features
ORDER BY store_id ASC, sale_date ASC
"""

df = con.execute(query).fetch_df()

# Format sale_date as string
df['sale_date'] = df['sale_date'].astype(str)

# Round numeric columns
df['daily_revenue'] = df['daily_revenue'].round(4)
df['ma7_revenue'] = df['ma7_revenue'].round(4)
df['ytd_revenue'] = df['ytd_revenue'].round(4)
df['wow_delta'] = df['wow_delta'].round(4)

# Write to CSV with empty string for NaN (wow_delta NULLs)
df.to_csv('features.csv', index=False, na_rep='')

print(f'Written features.csv with {len(df)} rows')
