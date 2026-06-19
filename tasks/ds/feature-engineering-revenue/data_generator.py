#!/usr/bin/env python3
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

# Ensure environment/data/ exists
data_dir = Path("environment/data")
data_dir.mkdir(parents=True, exist_ok=True)

stores = ['S001', 'S002', 'S003', 'S004']
start_date = date(2024, 1, 1)
num_days = 60  # 60 days per store

rows = []
for store_id in stores:
    base_revenue = random.uniform(500, 2000)
    for i in range(num_days):
        d = start_date + timedelta(days=i)
        # Add some trend and noise
        revenue = base_revenue + random.uniform(-100, 100) + i * random.uniform(0, 5)
        revenue = round(max(revenue, 50.0), 2)
        rows.append({'store_id': store_id, 'sale_date': d.isoformat(), 'daily_revenue': revenue})

# Shuffle slightly to ensure solution sorts correctly
random.shuffle(rows)

with open('environment/data/store_sales.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['store_id', 'sale_date', 'daily_revenue'])
    writer.writeheader()
    writer.writerows(rows)

print(f'Created store_sales.csv with {len(rows)} rows ({len(stores)} stores x {num_days} days)')
