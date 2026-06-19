from pathlib import Path
from pptx import Presentation
import openpyxl
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter, column_index_from_string
from copy import copy

def copy_cell_style(src, dst):
    """Copy formatting from source cell to destination cell."""
    if src.font:
        dst.font = copy(src.font)
    if src.fill:
        dst.fill = copy(src.fill)
    if src.border:
        dst.border = copy(src.border)
    if src.alignment:
        dst.alignment = copy(src.alignment)
    if src.number_format:
        dst.number_format = src.number_format

# Resolve paths relative to script location
ROOT = Path(__file__).resolve().parent
data_dir = ROOT / 'environment' / 'data'
output_dir = ROOT / 'output'
output_dir.mkdir(parents=True, exist_ok=True)

# Step 1: Extract table from presentation
print("Step 1: Extracting table from presentation...")
prs = Presentation(str(data_dir / 'edited_deck.pptx'))
slide = prs.slides[0]

# Find the table shape
table_shape = None
for shape in slide.shapes:
    if shape.has_table:
        table_shape = shape.table
        break

if not table_shape:
    raise ValueError("No table found on slide 1")

# Extract table data
pres_rows = table_shape.rows
pres_cols = table_shape.columns
pres_data = []

for row_idx, row in enumerate(pres_rows):
    row_data = []
    for col_idx, cell in enumerate(row.cells):
        row_data.append(cell.text.strip())
    pres_data.append(row_data)

print(f"Extracted presentation table: {len(pres_data)} rows x {len(pres_data[0])} cols")
print(f"Header: {pres_data[0]}")
print(f"Data rows: {len(pres_data) - 2} (excluding header and Grand Total)")

# Step 2: Open and analyze Excel workbook
print("\nStep 2: Opening Excel workbook...")
wb = openpyxl.load_workbook(str(data_dir / 'source.xlsx'), data_only=False)
ws = wb['Summary']

# Find the table
table_name = 'SummaryTable'
target_table = None
for table in ws.tables.values():
    if table.name == table_name:
        target_table = table
        break

if not target_table:
    raise ValueError(f"Table {table_name} not found")

original_ref = target_table.ref
print(f"Found table {table_name} with ref: {original_ref}")

# Parse the original table range
ref_parts = original_ref.split(':')
start_cell = ref_parts[0]
end_cell = ref_parts[1]

start_col = column_index_from_string(start_cell[0])
start_row = int(''.join(c for c in start_cell if c.isdigit()))
end_col = column_index_from_string(end_cell[0])
end_row = int(''.join(c for c in end_cell if c.isdigit()))

original_data_rows = end_row - start_row - 1  # Exclude header
print(f"Original table: rows {start_row}-{end_row}, {original_data_rows} data rows (including Grand Total)")

# Step 3: Map and update Excel cells
print("\nStep 3: Updating Excel cells...")

# Skip header row (row 0 in presentation, row 1 in Excel)
# Process data rows and Grand Total
pres_data_rows = pres_data[1:]  # Skip header

# Determine how many new rows we need to add
original_item_rows = original_data_rows - 1  # Exclude Grand Total row
new_item_rows = len(pres_data_rows) - 1  # Exclude Grand Total row
rows_to_add = new_item_rows - original_item_rows

print(f"Original item rows: {original_item_rows}")
print(f"New item rows: {new_item_rows}")
print(f"Rows to add: {rows_to_add}")

# Handle row insertion if needed
if rows_to_add > 0:
    print(f"Inserting {rows_to_add} new rows...")
    insert_row = start_row + 1 + original_item_rows
    ws.insert_rows(insert_row, rows_to_add)

    # Copy formatting from the row above
    source_row = insert_row - 1
    for col in range(start_col, end_col + 1):
        src_cell = ws.cell(row=source_row, column=col)
        for new_row in range(insert_row, insert_row + rows_to_add):
            dst_cell = ws.cell(row=new_row, column=col)
            copy_cell_style(src_cell, dst_cell)

# Update existing rows and add new ones
for pres_row_idx, pres_row in enumerate(pres_data_rows[:-1]):  # Exclude Grand Total
    excel_row = start_row + 1 + pres_row_idx

    # Update Item name
    ws.cell(row=excel_row, column=start_col, value=pres_row[0])

    # Update quarterly values as integers
    for col_idx in range(1, 4):  # Q1, Q2, Q3
        value = int(pres_row[col_idx])
        ws.cell(row=excel_row, column=start_col + col_idx, value=value)

    # Update or create Total formula using dynamic column letters
    total_col = start_col + 4
    col_b = get_column_letter(start_col + 1)
    col_c = get_column_letter(start_col + 2)
    col_d = get_column_letter(start_col + 3)
    ws.cell(row=excel_row, column=total_col, value=f'={col_b}{excel_row}+{col_c}{excel_row}+{col_d}{excel_row}')

# Handle Grand Total row
grand_total_pres_row = pres_data_rows[-1]
new_grand_total_row = start_row + 1 + new_item_rows

# Update Grand Total row
ws.cell(row=new_grand_total_row, column=start_col, value=grand_total_pres_row[0])

# Update Grand Total formulas for Q1, Q2, Q3
for col_idx in range(1, 4):
    col_letter = get_column_letter(start_col + col_idx)
    ws.cell(row=new_grand_total_row, column=start_col + col_idx,
            value=f'=SUM({col_letter}{start_row + 1}:{col_letter}{new_grand_total_row - 1})')

# Update Grand Total formula for Total column
total_col_letter = get_column_letter(start_col + 4)
ws.cell(row=new_grand_total_row, column=start_col + 4,
        value=f'=SUM({total_col_letter}{start_row + 1}:{total_col_letter}{new_grand_total_row - 1})')

print(f"Updated all data rows and Grand Total at row {new_grand_total_row}")

# Step 4: Update table reference
print("\nStep 4: Updating table reference...")
# Use ws.max_row to ensure table includes all rows
final_table_end_row = ws.max_row
new_table_ref = f'{get_column_letter(start_col)}{start_row}:{get_column_letter(end_col)}{final_table_end_row}'
print(f"Old table ref: {original_ref}")
print(f"New table ref: {new_table_ref}")

# Remove old table and create new one with updated range
del ws.tables[table_name]
new_table = Table(displayName=table_name, ref=new_table_ref)
style = TableStyleInfo(name='TableStyleMedium2', showFirstColumn=False,
                       showLastColumn=False, showRowStripes=True, showColumnStripes=False)
new_table.tableStyleInfo = style
ws.add_table(new_table)

print(f"Table {table_name} updated with new range")

# Step 5: Save the reconciled workbook
print("\nStep 5: Saving reconciled workbook...")
output_file = output_dir / 'reconciled.xlsx'
wb.save(str(output_file))
print(f"Saved {output_file}")

print("\n=== Reconciliation Complete ===")
print(f"Final table range: {new_table_ref}")
print(f"Total rows in table: {final_table_end_row - start_row + 1}")
