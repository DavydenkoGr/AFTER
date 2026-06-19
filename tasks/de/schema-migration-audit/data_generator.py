#!/usr/bin/env python3
"""Generate schema_migration_template.xlsx with placeholder cells."""
import openpyxl
from openpyxl import Workbook
import random
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

random.seed(42)

table_names = [
    "users", "orders", "products", "inventory", "transactions",
    "sessions", "logs", "events", "payments", "shipments",
    "reviews", "categories"
]

old_types = ["INT", "VARCHAR(50)", "TEXT", "FLOAT", "SMALLINT", "BIGINT"]
new_types = ["BIGINT", "VARCHAR(255)", "MEDIUMTEXT", "DOUBLE", "INT", "DECIMAL(18,2)"]

wb = Workbook()
ws = wb.active
ws.title = "MigrationSteps"

# Write headers
headers = ["step_id", "table_name", "old_type", "new_type", "row_count", "estimated_duration"]
ws.append(headers)

# Row 2: rate assumption row
# F2 holds the fixed rate (seconds per row)
rate = 0.005  # 0.005 seconds per row
ws["A2"] = "rate_assumption"
ws["B2"] = ""
ws["C2"] = ""
ws["D2"] = ""
ws["E2"] = ""
ws["F2"] = rate
ws["F2"].number_format = "0.00000"

# Data rows: rows 3 to 14 (12 migration steps)
num_steps = 12
placeholder_rows = set()

# Decide which rows get '???' placeholders (about half)
for i in range(3, 3 + num_steps):
    if random.random() < 0.5:
        placeholder_rows.add(i)

# Ensure at least 3 placeholder rows and at least 2 non-placeholder rows
all_rows = list(range(3, 3 + num_steps))
while len(placeholder_rows) < 3:
    candidate = random.choice(all_rows)
    placeholder_rows.add(candidate)
while len(placeholder_rows) > num_steps - 2:
    candidate = random.choice(list(placeholder_rows))
    placeholder_rows.remove(candidate)

for i, row_idx in enumerate(range(3, 3 + num_steps), start=1):
    step_id = i
    table = random.choice(table_names)
    old_t = random.choice(old_types)
    new_t = random.choice(new_types)
    row_count = random.randint(1000, 5000000)

    ws[f"A{row_idx}"] = step_id
    ws[f"B{row_idx}"] = table
    ws[f"C{row_idx}"] = old_t
    ws[f"D{row_idx}"] = new_t
    ws[f"E{row_idx}"] = row_count

    if row_idx in placeholder_rows:
        ws[f"F{row_idx}"] = "???"
    else:
        ws[f"F{row_idx}"] = f"=E{row_idx}*$F$2"
        ws[f"F{row_idx}"].number_format = "0.00"

wb.save(_ENV_DATA / "schema_migration_template.xlsx")
print(f"Created: {_ENV_DATA / 'schema_migration_template.xlsx'}")
print(f"  Data rows: {num_steps} (rows 3 to {2 + num_steps})")
print(f"  Placeholder rows (???): {sorted(placeholder_rows)}")
print(f"  Formula rows: {sorted(set(all_rows) - placeholder_rows)}")
