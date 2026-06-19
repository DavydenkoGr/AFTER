import pytest
from openpyxl import load_workbook
from datetime import datetime


@pytest.fixture(scope="module")
def wb_formulas():
    """Workbook opened with data_only=False (formulas preserved)."""
    return load_workbook("output/incident_sla.xlsx", data_only=False)


# ── 1. File is created and openable ──────────────────────────────────────────

def test_file_created():
    import os
    assert os.path.exists("output/incident_sla.xlsx"), "incident_sla.xlsx not found"


def test_workbook_opens_without_error(wb_formulas):
    assert wb_formulas is not None


# ── 2. Sheet names and order ──────────────────────────────────────────────────

def test_sheet_names(wb_formulas):
    names = wb_formulas.sheetnames
    assert "SLA_Targets" in names
    assert "Incidents" in names


def test_sheet_order(wb_formulas):
    names = wb_formulas.sheetnames
    assert names.index("SLA_Targets") < names.index("Incidents"), \
        "SLA_Targets must be the first sheet"


# ── 3. SLA_Targets sheet content ─────────────────────────────────────────────

def test_sla_targets_headers(wb_formulas):
    ws = wb_formulas["SLA_Targets"]
    assert ws["A1"].value == "Severity"
    assert ws["B1"].value == "Target_Hours"


def test_sla_targets_rows(wb_formulas):
    ws = wb_formulas["SLA_Targets"]
    severities = [ws[f"A{r}"].value for r in range(2, 6)]
    assert set(severities) == {"P1", "P2", "P3", "P4"}, \
        f"Expected P1-P4 in SLA_Targets, got {severities}"


def test_sla_targets_values(wb_formulas):
    ws = wb_formulas["SLA_Targets"]
    mapping = {ws[f"A{r}"].value: ws[f"B{r}"].value for r in range(2, 6)}
    assert mapping["P1"] == 4
    assert mapping["P2"] == 8
    assert mapping["P3"] == 24
    assert mapping["P4"] == 72


def test_sla_targets_exactly_four_data_rows(wb_formulas):
    ws = wb_formulas["SLA_Targets"]
    data_rows = [r for r in range(2, ws.max_row + 1) if ws[f"A{r}"].value is not None]
    assert len(data_rows) == 4


# ── 4. Incidents sheet structure ──────────────────────────────────────────────

def test_incidents_headers(wb_formulas):
    ws = wb_formulas["Incidents"]
    expected = ["ID", "Severity", "Open_Time", "Close_Time",
                "Resolution_Hours", "SLA_Breach"]
    actual = [ws.cell(1, c).value for c in range(1, 7)]
    assert actual == expected


def test_incidents_exactly_8_data_rows(wb_formulas):
    ws = wb_formulas["Incidents"]
    data_rows = [r for r in range(2, ws.max_row + 1)
                 if ws[f"A{r}"].value is not None]
    assert len(data_rows) == 8, f"Expected 8 data rows, found {len(data_rows)}"


# ── 5. Severity values ────────────────────────────────────────────────────────

def test_severity_values_valid(wb_formulas):
    ws = wb_formulas["Incidents"]
    valid = {"P1", "P2", "P3", "P4"}
    for row in range(2, 10):
        val = ws[f"B{row}"].value
        assert val in valid, f"Row {row} severity '{val}' not in {valid}"


def test_all_four_severities_present(wb_formulas):
    ws = wb_formulas["Incidents"]
    severities = {ws[f"B{r}"].value for r in range(2, 10)}
    assert severities == {"P1", "P2", "P3", "P4"}


# ── 6. Open_Time and Close_Time are datetime objects ─────────────────────────

def test_open_close_times_are_datetimes(wb_formulas):
    ws = wb_formulas["Incidents"]
    for row in range(2, 10):
        open_val  = ws[f"C{row}"].value
        close_val = ws[f"D{row}"].value
        assert isinstance(open_val, datetime), \
            f"Row {row} Open_Time is {type(open_val)}, expected datetime"
        assert isinstance(close_val, datetime), \
            f"Row {row} Close_Time is {type(close_val)}, expected datetime"


def test_close_time_after_open_time(wb_formulas):
    ws = wb_formulas["Incidents"]
    for row in range(2, 10):
        open_val  = ws[f"C{row}"].value
        close_val = ws[f"D{row}"].value
        assert close_val > open_val, \
            f"Row {row}: Close_Time {close_val} not after Open_Time {open_val}"


# ── 7. Resolution_Hours column contains formulas ──────────────────────────────

def test_resolution_hours_are_formulas(wb_formulas):
    ws = wb_formulas["Incidents"]
    for row in range(2, 10):
        val = ws[f"E{row}"].value
        assert isinstance(val, str) and val.startswith("="), \
            f"E{row} should be a formula, got: {val!r}"


def test_resolution_hours_formula_references_columns_c_d(wb_formulas):
    ws = wb_formulas["Incidents"]
    for row in range(2, 10):
        formula = ws[f"E{row}"].value.upper()
        assert f"C{row}" in formula or "C" in formula, \
            f"E{row} formula should reference column C: {formula}"
        assert f"D{row}" in formula or "D" in formula, \
            f"E{row} formula should reference column D: {formula}"


# ── 8. SLA_Breach column contains formulas referencing SLA_Targets ────────────

def test_sla_breach_are_formulas(wb_formulas):
    ws = wb_formulas["Incidents"]
    for row in range(2, 10):
        val = ws[f"F{row}"].value
        assert isinstance(val, str) and val.startswith("="), \
            f"F{row} should be a formula, got: {val!r}"


def test_sla_breach_formulas_reference_sla_targets_sheet(wb_formulas):
    ws = wb_formulas["Incidents"]
    for row in range(2, 10):
        formula = ws[f"F{row}"].value.upper()
        assert "SLA_TARGETS" in formula, \
            f"F{row} formula must reference SLA_Targets sheet: {formula}"


def test_sla_breach_formulas_contain_yes_no(wb_formulas):
    ws = wb_formulas["Incidents"]
    for row in range(2, 10):
        formula = ws[f"F{row}"].value.upper()
        assert "YES" in formula and "NO" in formula, \
            f"F{row} formula must contain YES and NO: {formula}"


def test_sla_breach_formulas_use_if(wb_formulas):
    ws = wb_formulas["Incidents"]
    for row in range(2, 10):
        formula = ws[f"F{row}"].value.upper()
        assert formula.startswith("=IF("), \
            f"F{row} formula should start with =IF(: {formula}"


# ── 9. Data Validation on Severity column ────────────────────────────────────

def test_data_validation_exists_on_incidents(wb_formulas):
    ws = wb_formulas["Incidents"]
    assert len(ws.data_validations.dataValidation) > 0, \
        "No data validations found on Incidents sheet"


def test_data_validation_is_list_type(wb_formulas):
    ws = wb_formulas["Incidents"]
    dv_list = ws.data_validations.dataValidation
    list_dvs = [dv for dv in dv_list if dv.type == "list"]
    assert len(list_dvs) > 0, "No list-type data validation found"


def test_data_validation_covers_severity_column(wb_formulas):
    ws = wb_formulas["Incidents"]
    dv_list = ws.data_validations.dataValidation
    found = False
    for dv in dv_list:
        sqref_str = str(dv.sqref).upper()
        if "B" in sqref_str:
            found = True
            break
    assert found, "No data validation covering column B found"


def test_data_validation_formula_contains_p1_p4(wb_formulas):
    ws = wb_formulas["Incidents"]
    dv_list = ws.data_validations.dataValidation
    for dv in dv_list:
        if dv.type == "list":
            formula = (dv.formula1 or "").upper()
            assert "P1" in formula and "P4" in formula, \
                f"DV formula should contain P1 and P4: {formula}"
            return
    pytest.fail("No list data validation with P1/P4 found")
