import pytest
from openpyxl import load_workbook


@pytest.fixture(scope="module")
def workbook_no_calc():
    """Workbook opened with data_only=False (sees formulas)."""
    return load_workbook("output/schema_migration_template.xlsx", data_only=False)


def test_no_placeholder_cells_remain(workbook_no_calc):
    ws = workbook_no_calc.active
    placeholders = [
        cell.coordinate
        for row in ws.iter_rows()
        for cell in row
        if cell.value == "???"
    ]
    assert placeholders == [], f"Found '???' in cells: {placeholders}"


def test_column_f_data_rows_are_formulas_or_numeric(workbook_no_calc):
    ws = workbook_no_calc.active
    # Rows 3 onward in column F should be formulas (strings starting with =)
    for row_idx in range(3, ws.max_row + 1):
        cell = ws[f"F{row_idx}"]
        val = cell.value
        assert val is not None, f"F{row_idx} is None"
        assert isinstance(val, str) and val.startswith("="), (
            f"F{row_idx} should be a formula, got {val!r}"
        )


def test_repaired_formulas_reference_f2_absolute(workbook_no_calc):
    ws = workbook_no_calc.active
    for row_idx in range(3, ws.max_row + 1):
        cell = ws[f"F{row_idx}"]
        val = cell.value
        if isinstance(val, str) and val.startswith("="):
            assert "$F$2" in val, (
                f"Formula in F{row_idx} does not use absolute reference $F$2: {val!r}"
            )


def test_repaired_formulas_reference_correct_row_e(workbook_no_calc):
    ws = workbook_no_calc.active
    for row_idx in range(3, ws.max_row + 1):
        cell = ws[f"F{row_idx}"]
        val = cell.value
        if isinstance(val, str) and val.startswith("="):
            assert f"E{row_idx}" in val, (
                f"Formula in F{row_idx} does not reference E{row_idx}: {val!r}"
            )


def test_f2_rate_cell_is_numeric(workbook_no_calc):
    ws = workbook_no_calc.active
    f2 = ws["F2"].value
    assert isinstance(f2, (int, float)), f"F2 should be numeric, got {f2!r}"


def test_headers_row_unchanged(workbook_no_calc):
    ws = workbook_no_calc.active
    expected_headers = ["step_id", "table_name", "old_type", "new_type", "row_count", "estimated_duration"]
    actual = [ws.cell(row=1, column=c).value for c in range(1, 7)]
    assert actual == expected_headers, f"Headers changed: {actual}"


def test_step_id_column_intact(workbook_no_calc):
    ws = workbook_no_calc.active
    for row_idx in range(3, ws.max_row + 1):
        val = ws[f"A{row_idx}"].value
        assert isinstance(val, int), f"A{row_idx} step_id should be int, got {val!r}"


def test_row_count_column_intact(workbook_no_calc):
    ws = workbook_no_calc.active
    for row_idx in range(3, ws.max_row + 1):
        val = ws[f"E{row_idx}"].value
        assert isinstance(val, int), f"E{row_idx} row_count should be int, got {val!r}"


def test_table_name_column_intact(workbook_no_calc):
    ws = workbook_no_calc.active
    for row_idx in range(3, ws.max_row + 1):
        val = ws[f"B{row_idx}"].value
        assert isinstance(val, str) and len(val) > 0, (
            f"B{row_idx} table_name should be non-empty string, got {val!r}"
        )


def test_number_format_on_repaired_cells(workbook_no_calc):
    ws = workbook_no_calc.active
    # All formula cells in column F (rows 3+) should have '0.00' format
    for row_idx in range(3, ws.max_row + 1):
        cell = ws[f"F{row_idx}"]
        if isinstance(cell.value, str) and cell.value.startswith("="):
            assert cell.number_format == "0.00", (
                f"F{row_idx} number_format should be '0.00', got {cell.number_format!r}"
            )


def test_exactly_one_sheet(workbook_no_calc):
    assert len(workbook_no_calc.sheetnames) == 1, (
        f"Expected 1 sheet, got {workbook_no_calc.sheetnames}"
    )


def test_data_rows_count_is_twelve(workbook_no_calc):
    ws = workbook_no_calc.active
    # Row 1 = headers, Row 2 = rate assumption, Rows 3-14 = data
    data_rows = ws.max_row - 2
    assert data_rows == 12, f"Expected 12 data rows, got {data_rows}"


def test_no_none_in_column_f_data_rows(workbook_no_calc):
    ws = workbook_no_calc.active
    for row_idx in range(3, ws.max_row + 1):
        val = ws[f"F{row_idx}"].value
        assert val is not None, f"F{row_idx} is None after repair"


def test_formula_structure_uses_multiplication(workbook_no_calc):
    ws = workbook_no_calc.active
    for row_idx in range(3, ws.max_row + 1):
        cell = ws[f"F{row_idx}"]
        val = cell.value
        if isinstance(val, str) and val.startswith("="):
            assert "*" in val, (
                f"Formula in F{row_idx} should use multiplication: {val!r}"
            )


def test_at_least_one_repaired_cell(workbook_no_calc):
    # Count formula cells in column F rows 3+ — at least one must be a formula
    ws = workbook_no_calc.active
    formula_cells = sum(
        1 for row_idx in range(3, ws.max_row + 1)
        if isinstance(ws[f"F{row_idx}"].value, str)
        and ws[f"F{row_idx}"].value.startswith("=")
    )
    assert formula_cells >= 1, "Should have at least one repaired (formula) cell"
