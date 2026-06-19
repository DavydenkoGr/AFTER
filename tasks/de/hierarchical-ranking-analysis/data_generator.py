#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

regions = ['North', 'South', 'East', 'West']
salespersons = {
    'North': ['Alice', 'Bob', 'Charlie'],
    'South': ['Diana', 'Eve', 'Frank'],
    'East': ['Grace', 'Henry', 'Iris'],
    'West': ['Jack', 'Karen', 'Leo']
}

start_date = datetime(2024, 1, 1)
records = []

for day_offset in range(120):
    current_date = start_date + timedelta(days=day_offset)
    for region in regions:
        num_transactions = random.randint(2, 5)
        for _ in range(num_transactions):
            salesperson = random.choice(salespersons[region])
            # Top-ranked salespersons (Alice, Diana, Grace, Jack) get higher amounts
            if salesperson in ['Alice', 'Diana', 'Grace', 'Jack']:
                amount = round(random.gauss(500, 80), 2)
            else:
                amount = round(random.gauss(350, 100), 2)
            amount = max(10, amount)  # Ensure positive
            records.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'region': region,
                'salesperson': salesperson,
                'amount': amount
            })

csv_path = data_dir / 'sales.csv'
with open(csv_path, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['date', 'region', 'salesperson', 'amount'])
    writer.writeheader()
    writer.writerows(records)

print(f"Generated {len(records)} sales transactions in {csv_path}")
print(f"Regions: {regions}")
print(f"Total records: {len(records)}")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
