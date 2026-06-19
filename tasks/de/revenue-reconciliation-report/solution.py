import duckdb
import pandas as pd

con = duckdb.connect()

query = """
WITH
-- Step 1: Aggregate transactions to daily revenue per region
daily_revenue AS (
    SELECT
        region,
        CAST(date AS DATE) AS date,
        ROUND(SUM(revenue), 2) AS daily_revenue
    FROM read_parquet('../environment/data/transactions.parquet')
    GROUP BY region, CAST(date AS DATE)
),

-- Step 2: Compute running revenue per region ordered by date
running AS (
    SELECT
        region,
        date,
        daily_revenue,
        ROUND(
            SUM(daily_revenue) OVER (
                PARTITION BY region
                ORDER BY date
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            ), 2
        ) AS running_revenue
    FROM daily_revenue
),

-- Step 3: Compute quarterly totals per region using conditional aggregation
quarterly AS (
    SELECT
        region,
        ROUND(SUM(CASE WHEN MONTH(date) BETWEEN 1 AND 3  THEN daily_revenue ELSE 0 END), 2) AS Q1,
        ROUND(SUM(CASE WHEN MONTH(date) BETWEEN 4 AND 6  THEN daily_revenue ELSE 0 END), 2) AS Q2,
        ROUND(SUM(CASE WHEN MONTH(date) BETWEEN 7 AND 9  THEN daily_revenue ELSE 0 END), 2) AS Q3,
        ROUND(SUM(CASE WHEN MONTH(date) BETWEEN 10 AND 12 THEN daily_revenue ELSE 0 END), 2) AS Q4
    FROM daily_revenue
    GROUP BY region
),

-- Step 4: Load expected daily totals
expected AS (
    SELECT
        region,
        CAST(date AS DATE) AS date,
        expected_total
    FROM read_parquet('../environment/data/expected_daily_totals.parquet')
),

-- Step 5: Join running revenue with quarterly totals
with_quarters AS (
    SELECT
        r.region,
        r.date,
        r.daily_revenue,
        r.running_revenue,
        q.Q1,
        q.Q2,
        q.Q3,
        q.Q4
    FROM running r
    JOIN quarterly q ON r.region = q.region
),

-- Step 6: Left join against expected totals (anti-pattern for missing rows)
reconciled AS (
    SELECT
        w.region,
        w.date,
        w.daily_revenue,
        w.running_revenue,
        w.Q1,
        w.Q2,
        w.Q3,
        w.Q4,
        e.expected_total,
        CASE
            WHEN e.expected_total IS NULL THEN NULL
            ELSE ROUND(w.daily_revenue - e.expected_total, 2)
        END AS discrepancy,
        CASE
            WHEN e.expected_total IS NULL THEN TRUE
            WHEN ABS(w.daily_revenue - e.expected_total) > 50.0 THEN TRUE
            ELSE FALSE
        END AS is_flagged
    FROM with_quarters w
    LEFT JOIN expected e
        ON w.region = e.region AND w.date = e.date
)

SELECT *
FROM reconciled
ORDER BY region ASC, date ASC
"""

result_df = con.execute(query).fetch_df()

# Ensure correct types
result_df['is_flagged'] = result_df['is_flagged'].astype(bool)
result_df['date'] = pd.to_datetime(result_df['date'])

con.execute("COPY (SELECT * FROM result_df) TO 'reconciliation_report.parquet' (FORMAT PARQUET)")
print(f"Written reconciliation_report.parquet with {len(result_df)} rows")
print(f"Flagged rows: {result_df['is_flagged'].sum()}")
con.close()
