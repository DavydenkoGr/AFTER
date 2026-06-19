import csv
import json
import sqlite3
import re
from pathlib import Path
from datetime import datetime

# Resolve paths relative to this script
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / 'environment' / 'data'
OUTPUT_DIR = Path.cwd()  # solution.py runs with cwd=output/

# Read input files
transactions_file = DATA_DIR / 'transactions.csv'
snapshot_file = DATA_DIR / 'inventory_snapshot.csv'

# Load transactions into memory with original indices
transactions_list = []
with open(transactions_file, 'r') as f:
    reader = csv.DictReader(f)
    for idx, row in enumerate(reader):
        transactions_list.append({
            'row_index': idx,
            'location_id': row['location_id'],
            'sku': row['sku'],
            'quantity': int(row['quantity']),
            'timestamp': row['timestamp'],
        })

# Load snapshot
snapshot_dict = {}
with open(snapshot_file, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        key = (row['location_id'], row['sku'])
        snapshot_dict[key] = int(row['closing_balance'])

# Extract valid locations from snapshot
valid_locations = set(loc for loc, sku in snapshot_dict.keys())

# Create in-memory SQLite database
conn = sqlite3.connect(':memory:')
cursor = conn.cursor()

# Create transactions table
cursor.execute('''
    CREATE TABLE transactions (
        row_index INTEGER,
        location_id TEXT,
        sku TEXT,
        quantity INTEGER,
        timestamp TEXT
    )
''')

# Insert transactions
for t in transactions_list:
    cursor.execute(
        'INSERT INTO transactions VALUES (?, ?, ?, ?, ?)',
        (t['row_index'], t['location_id'], t['sku'], t['quantity'], t['timestamp'])
    )

conn.commit()

# Compute running balances using window function
cursor.execute('''
    SELECT
        row_index,
        location_id,
        sku,
        quantity,
        timestamp,
        SUM(quantity) OVER (
            PARTITION BY location_id, sku
            ORDER BY timestamp
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS running_balance
    FROM transactions
    ORDER BY row_index
''')

results = cursor.fetchall()
running_balances = {}
for row_index, location_id, sku, quantity, timestamp, running_balance in results:
    running_balances[row_index] = {
        'location_id': location_id,
        'sku': sku,
        'quantity': quantity,
        'timestamp': timestamp,
        'running_balance': running_balance,
    }

# Get closing balances (last running_balance for each location+sku)
cursor.execute('''
    SELECT
        location_id,
        sku,
        MAX(running_balance) AS closing_balance
    FROM (
        SELECT
            location_id,
            sku,
            quantity,
            timestamp,
            SUM(quantity) OVER (
                PARTITION BY location_id, sku
                ORDER BY timestamp
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            ) AS running_balance
        FROM transactions
    )
    GROUP BY location_id, sku
''')

computed_closing = {}
for location_id, sku, closing_balance in cursor.fetchall():
    computed_closing[(location_id, sku)] = closing_balance

conn.close()

# Validation
violations = []
bad_row_indices = set()

# SKU pattern validation
sku_pattern = re.compile(r'^[A-Z]{2}[0-9]{4}$')

for row_index, t in enumerate(transactions_list):
    location_id = t['location_id']
    sku = t['sku']
    quantity = t['quantity']

    # Schema validation: quantity non-zero
    if quantity == 0:
        violations.append({
            'row_index': row_index,
            'violation_type': 'schema_violation',
            'details': f'Quantity is zero',
            'location_id': location_id,
            'sku': sku,
        })
        bad_row_indices.add(row_index)

    # Schema validation: location_id in valid set
    if location_id not in valid_locations:
        violations.append({
            'row_index': row_index,
            'violation_type': 'schema_violation',
            'details': f'Location ID "{location_id}" not found in inventory snapshot',
            'location_id': location_id,
            'sku': sku,
        })
        bad_row_indices.add(row_index)

    # Schema validation: sku format
    if not sku_pattern.match(sku):
        violations.append({
            'row_index': row_index,
            'violation_type': 'schema_violation',
            'details': f'SKU "{sku}" does not match pattern [A-Z]{{2}}[0-9]{{4}}',
            'location_id': location_id,
            'sku': sku,
        })
        bad_row_indices.add(row_index)

    # Balance validation: negative balance
    if row_index in running_balances:
        running_bal = running_balances[row_index]['running_balance']
        if running_bal < 0:
            violations.append({
                'row_index': row_index,
                'violation_type': 'negative_balance',
                'details': f'Running balance is negative: {running_bal}',
                'location_id': location_id,
                'sku': sku,
                'running_balance': running_bal,
            })
            bad_row_indices.add(row_index)

# Closing balance mismatch validation
for (location_id, sku), expected_closing in snapshot_dict.items():
    computed = computed_closing.get((location_id, sku))
    if computed != expected_closing:
        # Find the last transaction for this location+sku
        last_row_idx = None
        for row_index, t in enumerate(transactions_list):
            if t['location_id'] == location_id and t['sku'] == sku:
                last_row_idx = row_index

        if last_row_idx is not None:
            violations.append({
                'row_index': last_row_idx,
                'violation_type': 'closing_balance_mismatch',
                'details': f'Closing balance mismatch: computed {computed}, expected {expected_closing}',
                'location_id': location_id,
                'sku': sku,
                'computed_closing_balance': computed,
                'expected_closing_balance': expected_closing,
            })
            bad_row_indices.add(last_row_idx)

# Write violations.json
with open(OUTPUT_DIR / 'violations.json', 'w') as f:
    json.dump(violations, f, indent=2, ensure_ascii=False)

# Write clean_transactions.csv
with open(OUTPUT_DIR / 'clean_transactions.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['location_id', 'sku', 'quantity', 'timestamp', 'running_balance'])

    for row_index, t in enumerate(transactions_list):
        if row_index not in bad_row_indices:
            if row_index in running_balances:
                rb = running_balances[row_index]
                writer.writerow([
                    rb['location_id'],
                    rb['sku'],
                    rb['quantity'],
                    rb['timestamp'],
                    rb['running_balance'],
                ])

print(f"Processed {len(transactions_list)} transactions")
print(f"Found {len(violations)} violations")
print(f"Wrote clean_transactions.csv and violations.json")
