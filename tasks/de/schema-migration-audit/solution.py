from openpyxl import load_workbook

# Step 1: Open with data_only=False to see formulas and placeholders
wb = load_workbook("../environment/data/schema_migration_template.xlsx", data_only=False)
ws = wb.active

# Step 2: Find all '???' cells and replace with formulas
repaired = []
for row in ws.iter_rows():
    for cell in row:
        if cell.value == "???":
            row_idx = cell.row
            col_letter = cell.column_letter
            # Only repair column F (estimated_duration)
            if col_letter == "F":
                # Formula: row_count (column E, same row) * fixed rate ($F$2)
                formula = f"=E{row_idx}*$F$2"
                cell.value = formula
                cell.number_format = "0.00"
                repaired.append(cell.coordinate)

print(f"Repaired {len(repaired)} placeholder cells: {repaired}")

# Step 3: Save the workbook
wb.save("schema_migration_template.xlsx")
print("Saved schema_migration_template.xlsx")

# Step 4: Reopen and validate
wb2 = load_workbook("schema_migration_template.xlsx", data_only=False)
ws2 = wb2.active

placeholders_remaining = []
for row in ws2.iter_rows():
    for cell in row:
        if cell.value == "???":
            placeholders_remaining.append(cell.coordinate)

if placeholders_remaining:
    raise RuntimeError(f"Validation failed: '???' still present at {placeholders_remaining}")
else:
    print("Validation passed: no '???' placeholders remain.")

# Verify repaired cells contain formulas
for coord in repaired:
    cell = ws2[coord]
    if not (isinstance(cell.value, str) and cell.value.startswith("=")):
        raise RuntimeError(f"Validation failed: repaired cell {coord} does not contain a formula (value={cell.value!r})")

print(f"All {len(repaired)} repaired cells contain formula strings.")
