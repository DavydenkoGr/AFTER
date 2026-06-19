#!/usr/bin/env python3
"""data_generator (restored from SkillStorage gen_files.py).

Runs the original LLM-generated data-generation logic and writes all
generated input files directly to environment/data/.
"""
import pandas as pd
import numpy as np
from datetime import date, timedelta
import random
import duckdb
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

random.seed(42)
np.random.seed(42)

regions = ["North", "South", "East", "West"]
start_date = date(2024, 1, 1)
end_date = date(2024, 12, 31)

# Generate transactions
transactions = []
tx_id = 1
current = start_date
while current <= end_date:
    for region in regions:
        # 1-4 transactions per region per day
        n_tx = random.randint(1, 4)
        for _ in range(n_tx):
            revenue = round(random.uniform(100.0, 2000.0), 2)
            transactions.append({
                "transaction_id": f"TX{tx_id:06d}",
                "region": region,
                "date": current,
                "revenue": revenue
            })
            tx_id += 1
    current += timedelta(days=1)

tx_df = pd.DataFrame(transactions)
tx_df["date"] = pd.to_datetime(tx_df["date"])

con = duckdb.connect()
tx_out = _ENV_DATA / "transactions.parquet"
con.execute(f"COPY (SELECT * FROM tx_df) TO '{tx_out}' (FORMAT PARQUET)")
print(f"Created transactions.parquet with {len(tx_df)} rows")

# Compute actual daily totals
daily = tx_df.groupby(["region", "date"])["revenue"].sum().reset_index()
daily.columns = ["region", "date", "actual_total"]

# Generate expected_daily_totals: mostly matching, some missing, some with discrepancies
expected_rows = []
for _, row in daily.iterrows():
    r = random.random()
    if r < 0.05:
        # Missing: skip this row entirely (5% missing)
        continue
    elif r < 0.12:
        # Large discrepancy (> 50)
        noise = random.choice([-1, 1]) * random.uniform(60.0, 300.0)
        expected_rows.append({
            "region": row["region"],
            "date": row["date"],
            "expected_total": round(row["actual_total"] + noise, 2)
        })
    elif r < 0.20:
        # Small discrepancy (<= 50)
        noise = random.choice([-1, 1]) * random.uniform(1.0, 45.0)
        expected_rows.append({
            "region": row["region"],
            "date": row["date"],
            "expected_total": round(row["actual_total"] + noise, 2)
        })
    else:
        # Exact match
        expected_rows.append({
            "region": row["region"],
            "date": row["date"],
            "expected_total": round(row["actual_total"], 2)
        })

exp_df = pd.DataFrame(expected_rows)
exp_df["date"] = pd.to_datetime(exp_df["date"])

exp_out = _ENV_DATA / "expected_daily_totals.parquet"
con.execute(f"COPY (SELECT * FROM exp_df) TO '{exp_out}' (FORMAT PARQUET)")
print(f"Created expected_daily_totals.parquet with {len(exp_df)} rows")
print(f"Missing entries: {len(daily) - len(exp_df)}")
con.close()
