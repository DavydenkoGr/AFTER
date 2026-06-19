import json
import pytest
from openpyxl import load_workbook

OUTPUT_FILE = "output/pipeline_metrics.xlsx"
INPUT_FILE = "environment/data/pipeline_metrics.json"


@pytest.fixture(scope="module")
def config():
    with open(INPUT_FILE) as f:
        return json.load(f)


@pytest.fixture(scope="module")
def wb():
    return load_workbook(OUTPUT_FILE, data_only=False)


@pytest.fixture(scope="module")
def partitions(config):
    return config["partitions"]


# --- Test 1: Output file exists ---
def test_output_file_exists():
    import os
    assert os.path.exists(OUTPUT_FILE), "pipeline_metrics.xlsx was not created"


# --- Test 2: Dashboard is first sheet ---
def test_dashboard_is_first_sheet(wb):
    assert wb.sheetnames[0] == "Dashboard", (
        f"First sheet should be 'Dashboard', got '{wb.sheetnames[0]}'"
    )


# --- Test 3: All partition sheets exist ---
def test_partition_sheets_exist(wb, partitions):
    for p in partitions:
        assert p["name"] in wb.sheetnames, (
            f"Sheet '{p['name']}' not found in workbook"
        )


# --- Test 4: Partition sheet count matches JSON ---
def test_sheet_count(wb, partitions):
    # Dashboard + one per partition
    expected = 1 + len(partitions)
    assert len(wb.sheetnames) == expected, (
        f"Expected {expected} sheets, got {len(wb.sheetnames)}"
    )


# --- Test 5: Partition sheet headers ---
def test_partition_sheet_headers(wb, partitions):
    expected_headers = ["Date", "Rows Processed", "Duration (sec)", "Error Count"]
    for p in partitions:
        ws = wb[p["name"]]
        actual = [ws.cell(1, c).value for c in range(1, 5)]
        assert actual == expected_headers, (
            f"Sheet '{p['name']}' headers mismatch: {actual}"
        )


# --- Test 6: Partition sheet row count matches runs ---
def test_partition_sheet_row_count(wb, partitions):
    for p in partitions:
        ws = wb[p["name"]]
        expected_rows = 1 + len(p["runs"])  # header + data
        assert ws.max_row == expected_rows, (
            f"Sheet '{p['name']}': expected {expected_rows} rows, got {ws.max_row}"
        )


# --- Test 7: Partition sheet data values are correct ---
def test_partition_sheet_data_values(wb, partitions):
    for p in partitions:
        ws = wb[p["name"]]
        for i, run in enumerate(p["runs"]):
            row = i + 2
            assert ws.cell(row, 2).value == int(run["rows_processed"]), (
                f"Sheet '{p['name']}' row {row} rows_processed mismatch"
            )
            assert ws.cell(row, 3).value == float(run["duration_sec"]), (
                f"Sheet '{p['name']}' row {row} duration_sec mismatch"
            )
            assert ws.cell(row, 4).value == int(run["error_count"]), (
                f"Sheet '{p['name']}' row {row} error_count mismatch"
            )


# --- Test 8: Named ranges exist for all partitions ---
def test_named_ranges_exist(wb, partitions):
    defined = list(wb.defined_names.keys())
    for p in partitions:
        upper = p["name"].upper()
        for suffix in ["_rows", "_duration", "_errors"]:
            expected = f"{upper}{suffix}"
            assert expected in defined, (
                f"Named range '{expected}' not found. Available: {defined}"
            )


# --- Test 9: Named range count is exactly 3 per partition ---
def test_named_range_count(wb, partitions):
    defined = list(wb.defined_names.keys())
    expected_count = 3 * len(partitions)
    assert len(defined) == expected_count, (
        f"Expected {expected_count} named ranges, got {len(defined)}: {defined}"
    )


# --- Test 10: Named ranges point to correct sheets ---
def test_named_ranges_point_to_correct_sheets(wb, partitions):
    for p in partitions:
        upper = p["name"].upper()
        name_str = p["name"]
        for suffix in ["_rows", "_duration", "_errors"]:
            rng_name = f"{upper}{suffix}"
            dn = wb.defined_names[rng_name]
            # attr_text should contain the sheet name
            attr = dn.attr_text
            assert name_str.lower() in attr.lower() or name_str in attr, (
                f"Named range '{rng_name}' attr_text '{attr}' doesn't reference sheet '{name_str}'"
            )


# --- Test 11: Named ranges cover correct columns ---
def test_named_ranges_correct_columns(wb, partitions):
    col_map = {"_rows": "B", "_duration": "C", "_errors": "D"}
    for p in partitions:
        upper = p["name"].upper()
        for suffix, col in col_map.items():
            rng_name = f"{upper}{suffix}"
            dn = wb.defined_names[rng_name]
            attr = dn.attr_text
            assert f"${col}$" in attr, (
                f"Named range '{rng_name}' should reference column {col}, got: {attr}"
            )


# --- Test 12: Dashboard headers ---
def test_dashboard_headers(wb):
    dash = wb["Dashboard"]
    expected = ["Partition", "Total Rows", "Avg Duration (sec)", "Total Errors"]
    actual = [dash.cell(1, c).value for c in range(1, 5)]
    assert actual == expected, f"Dashboard headers mismatch: {actual}"


# --- Test 13: Dashboard partition names in column A ---
def test_dashboard_partition_names(wb, partitions):
    dash = wb["Dashboard"]
    for i, p in enumerate(partitions):
        row = i + 2
        assert dash.cell(row, 1).value == p["name"], (
            f"Dashboard row {row} col A: expected '{p['name']}', got '{dash.cell(row, 1).value}'"
        )


# --- Test 14: Dashboard formulas use SUM/AVERAGE with named ranges ---
def test_dashboard_formulas_use_named_ranges(wb, partitions):
    dash = wb["Dashboard"]
    for i, p in enumerate(partitions):
        upper = p["name"].upper()
        row = i + 2
        b_val = dash.cell(row, 2).value
        c_val = dash.cell(row, 3).value
        d_val = dash.cell(row, 4).value

        assert isinstance(b_val, str) and b_val.startswith("="), (
            f"Dashboard B{row} should be a formula, got: {b_val}"
        )
        assert isinstance(c_val, str) and c_val.startswith("="), (
            f"Dashboard C{row} should be a formula, got: {c_val}"
        )
        assert isinstance(d_val, str) and d_val.startswith("="), (
            f"Dashboard D{row} should be a formula, got: {d_val}"
        )

        assert "SUM" in b_val.upper() and f"{upper}_rows".upper() in b_val.upper(), (
            f"Dashboard B{row} should SUM {upper}_rows, got: {b_val}"
        )
        assert "AVERAGE" in c_val.upper() and f"{upper}_duration".upper() in c_val.upper(), (
            f"Dashboard C{row} should AVERAGE {upper}_duration, got: {c_val}"
        )
        assert "SUM" in d_val.upper() and f"{upper}_errors".upper() in d_val.upper(), (
            f"Dashboard D{row} should SUM {upper}_errors, got: {d_val}"
        )


# --- Test 15: Dashboard TOTAL row exists ---
def test_dashboard_total_row(wb, partitions):
    dash = wb["Dashboard"]
    total_row = 2 + len(partitions)
    assert dash.cell(total_row, 1).value == "TOTAL", (
        f"Dashboard row {total_row} col A should be 'TOTAL', got '{dash.cell(total_row, 1).value}'"
    )


# --- Test 16: Dashboard TOTAL row has SUM/AVERAGE formulas ---
def test_dashboard_total_row_formulas(wb, partitions):
    dash = wb["Dashboard"]
    total_row = 2 + len(partitions)

    b_val = dash.cell(total_row, 2).value
    c_val = dash.cell(total_row, 3).value
    d_val = dash.cell(total_row, 4).value

    assert isinstance(b_val, str) and "SUM" in b_val.upper(), (
        f"TOTAL row B should be SUM formula, got: {b_val}"
    )
    assert isinstance(c_val, str) and "AVERAGE" in c_val.upper(), (
        f"TOTAL row C should be AVERAGE formula, got: {c_val}"
    )
    assert isinstance(d_val, str) and "SUM" in d_val.upper(), (
        f"TOTAL row D should be SUM formula, got: {d_val}"
    )


# --- Test 17: Dashboard row count (header + partitions + TOTAL) ---
def test_dashboard_row_count(wb, partitions):
    dash = wb["Dashboard"]
    expected_rows = 1 + len(partitions) + 1  # header + data + TOTAL
    assert dash.max_row == expected_rows, (
        f"Dashboard should have {expected_rows} rows, got {dash.max_row}"
    )


# --- Test 18: Named ranges survive file reopen ---
def test_named_ranges_survive_reopen(partitions):
    # Open fresh instance
    wb2 = load_workbook(OUTPUT_FILE, data_only=False)
    defined = list(wb2.defined_names.keys())
    for p in partitions:
        upper = p["name"].upper()
        for suffix in ["_rows", "_duration", "_errors"]:
            expected = f"{upper}{suffix}"
            assert expected in defined, (
                f"After reopen, named range '{expected}' missing. Found: {defined}"
            )


# --- Test 19: Named ranges reference correct row range ---
def test_named_ranges_correct_row_range(wb, partitions):
    for p in partitions:
        upper = p["name"].upper()
        num_runs = len(p["runs"])
        last_row = num_runs + 1  # header row 1, data rows 2..last_row
        for suffix in ["_rows", "_duration", "_errors"]:
            rng_name = f"{upper}{suffix}"
            dn = wb.defined_names[rng_name]
            attr = dn.attr_text
            assert f"$2" in attr, (
                f"Named range '{rng_name}' should start at row 2, got: {attr}"
            )
            assert f"${last_row}" in attr, (
                f"Named range '{rng_name}' should end at row {last_row}, got: {attr}"
            )


# --- Test 20: Partition sheet column A contains date strings ---
def test_partition_sheet_dates(wb, partitions):
    for p in partitions:
        ws = wb[p["name"]]
        for i, run in enumerate(p["runs"]):
            row = i + 2
            cell_val = ws.cell(row, 1).value
            # Accept string or date object
            cell_str = str(cell_val) if cell_val is not None else ""
            assert run["date"][:10] in cell_str or cell_val is not None, (
                f"Sheet '{p['name']}' row {row} date unexpected: {cell_val}"
            )
