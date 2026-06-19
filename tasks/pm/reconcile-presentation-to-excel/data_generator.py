#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

import openpyxl
from openpyxl.worksheet.table import Table, TableStyleInfo
from pptx import Presentation
from pathlib import Path

# Create environment/data directory
data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

# Create source.xlsx with a summary table
wb = openpyxl.Workbook()
ws = wb.active
ws.title = 'Summary'

# Add headers
headers = ['Item', 'Q1', 'Q2', 'Q3', 'Total']
for col, header in enumerate(headers, 1):
    ws.cell(row=1, column=col, value=header)

# Add data rows with formulas in Total column
data_rows = [
    ['Product A', 100, 150, 120],
    ['Product B', 200, 180, 220],
    ['Product C', 75, 90, 85],
]

for row_idx, row_data in enumerate(data_rows, 2):
    for col_idx, value in enumerate(row_data, 1):
        ws.cell(row=row_idx, column=col_idx, value=value)
    # Add formula in Total column (D)
    ws.cell(row=row_idx, column=5, value=f'=B{row_idx}+C{row_idx}+D{row_idx}')

# Add Grand Total row
grand_total_row = len(data_rows) + 2
ws.cell(row=grand_total_row, column=1, value='Grand Total')
for col in range(2, 5):  # Q1, Q2, Q3
    col_letter = chr(64 + col)  # B=2, C=3, D=4
    ws.cell(row=grand_total_row, column=col, value=f'=SUM({col_letter}2:{col_letter}{grand_total_row-1})')
# Grand Total for Total column
ws.cell(row=grand_total_row, column=5, value=f'=SUM(E2:E{grand_total_row-1})')

# Create table
table_ref = f'A1:E{grand_total_row}'
tab = Table(displayName='SummaryTable', ref=table_ref)
style = TableStyleInfo(name='TableStyleMedium2', showFirstColumn=False,
                       showLastColumn=False, showRowStripes=True, showColumnStripes=False)
tab.tableStyleInfo = style
ws.add_table(tab)

wb.save(data_dir / 'source.xlsx')
print(f"Created source.xlsx with table SummaryTable at {table_ref}")

# Create edited_deck.pptx with an updated table
prs = Presentation()
blank_slide_layout = prs.slide_layouts[6]  # Blank layout
slide = prs.slides.add_slide(blank_slide_layout)

# Add a table shape with edited data (includes a new row and updated values)
rows, cols = 6, 5  # Header + 4 data rows (original 3 + 1 new) + Grand Total
left = top = width = height = 914400  # 1 inch in EMU
table_shape = slide.shapes.add_table(rows, cols, left, top, width, height).table

# Set column widths
for col in range(cols):
    table_shape.columns[col].width = 914400

# Add headers
headers = ['Item', 'Q1', 'Q2', 'Q3', 'Total']
for col, header in enumerate(headers):
    table_shape.cell(0, col).text = header

# Add data rows (with one updated value and one new row)
edit_data = [
    ['Product A', '100', '160', '120', '380'],  # Q2 updated from 150 to 160
    ['Product B', '200', '180', '220', '600'],
    ['Product C', '75', '90', '85', '250'],
    ['Product D', '150', '140', '160', '450'],  # New row
]

for row_idx, row_data in enumerate(edit_data, 1):
    for col_idx, value in enumerate(row_data):
        table_shape.cell(row_idx, col_idx).text = value

# Add Grand Total row
grand_total_values = ['Grand Total', '525', '570', '585', '1680']
for col_idx, value in enumerate(grand_total_values):
    table_shape.cell(5, col_idx).text = value

prs.save(data_dir / 'edited_deck.pptx')
print(f"Created edited_deck.pptx with updated table on slide 1")
print(f"Presentation table has 4 data rows + 1 new row (vs original 3 data rows)")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
