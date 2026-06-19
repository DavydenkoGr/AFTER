#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

import csv
import json
from pathlib import Path
from datetime import datetime, timedelta
import random

random.seed(42)

data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

# Generate transactions.csv
transactions = []
locations = ['LOC1', 'LOC2', 'LOC3']
skus = ['AB0001', 'CD1234', 'EF5678', 'GH9012']
base_time = datetime(2024, 1, 1, 8, 0, 0)

# LOC1, AB0001: 10, -5, -10 (should trigger negative balance on row 2)
transactions.append(('LOC1', 'AB0001', 10, base_time.isoformat()))
transactions.append(('LOC1', 'AB0001', -5, (base_time + timedelta(hours=1)).isoformat()))
transactions.append(('LOC1', 'AB0001', -10, (base_time + timedelta(hours=2)).isoformat()))

# LOC1, CD1234: 20, -5 (closing balance 15, snapshot says 20 - mismatch)
transactions.append(('LOC1', 'CD1234', 20, (base_time + timedelta(hours=3)).isoformat()))
transactions.append(('LOC1', 'CD1234', -5, (base_time + timedelta(hours=4)).isoformat()))

# LOC2, AB0001: 30, -10 (closing balance 20, snapshot says 20 - match)
transactions.append(('LOC2', 'AB0001', 30, (base_time + timedelta(hours=5)).isoformat()))
transactions.append(('LOC2', 'AB0001', -10, (base_time + timedelta(hours=6)).isoformat()))

# LOC2, EF5678: 0 (schema violation - quantity is zero)
transactions.append(('LOC2', 'EF5678', 0, (base_time + timedelta(hours=7)).isoformat()))

# LOC3, GH9012: 50 (valid)
transactions.append(('LOC3', 'GH9012', 50, (base_time + timedelta(hours=8)).isoformat()))

# Invalid SKU format
transactions.append(('LOC3', 'INVALID', 5, (base_time + timedelta(hours=9)).isoformat()))

# Invalid location_id (not in snapshot)
transactions.append(('LOC_UNKNOWN', 'AB0001', 10, (base_time + timedelta(hours=10)).isoformat()))

with open(data_dir / 'transactions.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['location_id', 'sku', 'quantity', 'timestamp'])
    writer.writerows(transactions)

print(f"Created {data_dir / 'transactions.csv'} with {len(transactions)} transactions")

# Generate inventory_snapshot.csv
snapshot = [
    ('LOC1', 'AB0001', -5),  # matches closing balance from transactions
    ('LOC1', 'CD1234', 20),  # does NOT match (computed is 15)
    ('LOC2', 'AB0001', 20),  # matches closing balance
    ('LOC2', 'EF5678', 0),   # no transactions (or only invalid ones)
    ('LOC3', 'GH9012', 50),  # matches closing balance
]

with open(data_dir / 'inventory_snapshot.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['location_id', 'sku', 'closing_balance'])
    writer.writerows(snapshot)

print(f"Created {data_dir / 'inventory_snapshot.csv'} with {len(snapshot)} snapshot entries")
print("Data generation complete.")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
