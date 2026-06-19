#!/usr/bin/env python3
"""Generate card_transactions.csv for transaction velocity anomaly task."""
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from pathlib import Path

# Ensure environment/data/ exists
data_dir = Path("environment/data")
data_dir.mkdir(parents=True, exist_ok=True)

random.seed(42)
np.random.seed(42)

N_CARDS = 120
N_TRANSACTIONS = 2000

categories = ["grocery", "travel", "dining", "entertainment", "fuel", "retail"]

base_date = datetime(2024, 3, 31, 23, 59, 59)

rows = []
for _ in range(N_TRANSACTIONS):
    card_id = f"CARD_{random.randint(1, N_CARDS):04d}"
    days_back = random.expovariate(1/15)  # exponential, mean 15 days back
    days_back = min(days_back, 60)
    ts = base_date - timedelta(days=days_back, seconds=random.randint(0, 86400))
    amount = round(random.uniform(5.0, 500.0), 2)
    category = random.choice(categories)
    rows.append({"card_id": card_id, "ts": ts.strftime("%Y-%m-%d %H:%M:%S"), "amount": amount, "merchant_category": category})

# Add some high-velocity cards to ensure 95th pct flagging is meaningful
for i in range(1, 8):
    card_id = f"CARD_HIGH_{i:02d}"
    for j in range(25):  # many transactions in last 7 days
        days_back = random.uniform(0, 6)
        ts = base_date - timedelta(days=days_back, seconds=random.randint(0, 3600))
        amount = round(random.uniform(10.0, 200.0), 2)
        category = random.choice(categories)
        rows.append({"card_id": card_id, "ts": ts.strftime("%Y-%m-%d %H:%M:%S"), "amount": amount, "merchant_category": category})

df = pd.DataFrame(rows)
df.to_csv(data_dir / "card_transactions.csv", index=False)
print(f"Created card_transactions.csv with {len(df)} rows and {df['card_id'].nunique()} unique cards")
