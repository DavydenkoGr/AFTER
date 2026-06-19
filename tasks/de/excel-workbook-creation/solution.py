import json
from openpyxl import Workbook, load_workbook
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.utils import quote_sheetname, get_column_letter

# Load input from ../environment/data/ (cwd is output/)
with open("../environment/data/pipeline_metrics.json") as f:
    config = json.load(f)

partitions = config["partitions"]

# Create workbook
wb = Workbook()
# Remove default sheet; we'll add Dashboard first
wb.remove(wb.active)

# Create Dashboard sheet first (will be index 0)
dash = wb.create_sheet("Dashboard")

# Create partition sheets
partition_meta = []  # (name, last_row)
for p in partitions:
    name = p["name"]
    runs = p["runs"]
    ws = wb.create_sheet(name)

    # Write headers
    ws.append(["Date", "Rows Processed", "Duration (sec)", "Error Count"])

    # Write data rows
    for run in runs:
        ws.append([
            run["date"],
            int(run["rows_processed"]),
            float(run["duration_sec"]),
            int(run["error_count"])
        ])

    last_row = len(runs) + 1  # 1-indexed, header is row 1, data starts row 2
    partition_meta.append((name, last_row))

    # Register named ranges for this partition
    sheet_ref = quote_sheetname(name)
    upper = name.upper()

    # rows named range -> column B
    rows_range = f"{sheet_ref}!$B$2:$B${last_row}"
    wb.defined_names[f"{upper}_rows"] = DefinedName(f"{upper}_rows", attr_text=rows_range)

    # duration named range -> column C
    dur_range = f"{sheet_ref}!$C$2:$C${last_row}"
    wb.defined_names[f"{upper}_duration"] = DefinedName(f"{upper}_duration", attr_text=dur_range)

    # errors named range -> column D
    err_range = f"{sheet_ref}!$D$2:$D${last_row}"
    wb.defined_names[f"{upper}_errors"] = DefinedName(f"{upper}_errors", attr_text=err_range)

# Build Dashboard sheet
dash.append(["Partition", "Total Rows", "Avg Duration (sec)", "Total Errors"])

for i, (name, _last_row) in enumerate(partition_meta):
    upper = name.upper()
    row_num = i + 2  # row 2 onward
    dash.append([
        name,
        f"=SUM({upper}_rows)",
        f"=AVERAGE({upper}_duration)",
        f"=SUM({upper}_errors)"
    ])

# Summary row
num_partitions = len(partition_meta)
first_data_row = 2
last_data_row = 1 + num_partitions

dash.append([
    "TOTAL",
    f"=SUM(B{first_data_row}:B{last_data_row})",
    f"=AVERAGE(C{first_data_row}:C{last_data_row})",
    f"=SUM(D{first_data_row}:D{last_data_row})"
])

# Save workbook (bare name lands in output/ because cwd is output/)
wb.save("pipeline_metrics.xlsx")

# Validate by reopening
wb2 = load_workbook("pipeline_metrics.xlsx", data_only=False)
print("Sheets:", wb2.sheetnames)
print("Named ranges:", list(wb2.defined_names.keys()))
print("Dashboard[A1]:", wb2["Dashboard"]["A1"].value)
print("Saved pipeline_metrics.xlsx successfully.")
