import os
import pytest
from openpyxl import load_workbook
import numpy as np
from sklearn.linear_model import LinearRegression

OUTPUT_FILE = "output/regression_residuals.xlsx"

@pytest.fixture(scope="module")
def wb_formulas():
    """Load workbook with data_only=False to inspect formulas."""
    wb = load_workbook(OUTPUT_FILE, data_only=False)
    return wb

@pytest.fixture(scope="module")
def ws_formulas(wb_formulas):
    return wb_formulas["Residuals"]

@pytest.fixture(scope="module")
def expected_data():
    """Recompute expected values using same seed."""
    np.random.seed(42)
    n = 50
    X = np.random.uniform(0, 10, n)
    y = 2.5 * X + 1.0 + np.random.normal(0, 1.5, n)
    X_reshaped = X.reshape(-1, 1)
    model = LinearRegression()
    model.fit(X_reshaped, y)
    predictions = model.predict(X_reshaped)
    residuals = y - predictions
    return {"y": y, "predictions": predictions, "residuals": residuals, "n": n}


def test_output_file_exists():
    """The output file must exist."""
    assert os.path.exists(OUTPUT_FILE), f"{OUTPUT_FILE} not found"


def test_sheet_name(ws_formulas):
    """Sheet must be named 'Residuals'."""
    wb = load_workbook(OUTPUT_FILE, data_only=False)
    assert "Residuals" in wb.sheetnames


def test_header_row(ws_formulas):
    """Headers A1:D1 must be correct."""
    ws = ws_formulas
    assert ws["A1"].value == "Actual"
    assert ws["B1"].value == "Predicted"
    assert ws["C1"].value == "Residual"
    assert ws["D1"].value == "Outlier_Flag"


def test_summary_labels(ws_formulas):
    """E1 must be 'RMSE' and F1 must be 'MAE'."""
    ws = ws_formulas
    assert ws["E1"].value == "RMSE"
    assert ws["F1"].value == "MAE"


def test_data_row_count(ws_formulas):
    """There must be exactly 50 data rows (rows 2-51)."""
    ws = ws_formulas
    # Check that row 51 has data and row 52 column A is empty
    assert ws["A51"].value is not None
    # Row 52 column A should be empty (no extra data rows)
    assert ws["A52"].value is None


def test_actual_values_numeric(ws_formulas, expected_data):
    """Column A values must be numeric and match expected y values."""
    ws = ws_formulas
    for i in range(50):
        row = i + 2
        val = ws[f"A{row}"].value
        assert isinstance(val, (int, float)), f"A{row} is not numeric: {val}"
        assert abs(val - expected_data["y"][i]) < 1e-6, \
            f"A{row} mismatch: {val} vs {expected_data['y'][i]}"


def test_predicted_values_numeric(ws_formulas, expected_data):
    """Column B values must be numeric and match expected predictions."""
    ws = ws_formulas
    for i in range(50):
        row = i + 2
        val = ws[f"B{row}"].value
        assert isinstance(val, (int, float)), f"B{row} is not numeric: {val}"
        assert abs(val - expected_data["predictions"][i]) < 1e-6, \
            f"B{row} mismatch: {val} vs {expected_data['predictions'][i]}"


def test_residual_values_numeric(ws_formulas, expected_data):
    """Column C values must be numeric and match expected residuals."""
    ws = ws_formulas
    for i in range(50):
        row = i + 2
        val = ws[f"C{row}"].value
        assert isinstance(val, (int, float)), f"C{row} is not numeric: {val}"
        assert abs(val - expected_data["residuals"][i]) < 1e-6, \
            f"C{row} mismatch: {val} vs {expected_data['residuals'][i]}"


def test_outlier_flag_column_d_are_formulas(ws_formulas):
    """All D2:D51 cells must contain formula strings starting with '='."""
    ws = ws_formulas
    for i in range(50):
        row = i + 2
        val = ws[f"D{row}"].value
        assert isinstance(val, str), f"D{row} is not a string: {val!r}"
        assert val.startswith("="), f"D{row} does not start with '=': {val!r}"


def test_outlier_flag_formulas_contain_if_and_stdev(ws_formulas):
    """D column formulas must reference IF and STDEV."""
    ws = ws_formulas
    for i in range(50):
        row = i + 2
        val = ws[f"D{row}"].value
        upper = val.upper()
        assert "IF" in upper, f"D{row} formula missing IF: {val}"
        assert "STDEV" in upper, f"D{row} formula missing STDEV: {val}"


def test_outlier_flag_formulas_reference_residual_column(ws_formulas):
    """D column formulas must reference column C (residuals)."""
    ws = ws_formulas
    for i in range(50):
        row = i + 2
        val = ws[f"D{row}"].value
        assert "C" in val, f"D{row} formula does not reference column C: {val}"


def test_rmse_formula_is_formula_string(ws_formulas):
    """E2 must be a formula string starting with '='."""
    ws = ws_formulas
    val = ws["E2"].value
    assert isinstance(val, str), f"E2 is not a string: {val!r}"
    assert val.startswith("="), f"E2 does not start with '=': {val!r}"


def test_rmse_formula_contains_sqrt_and_sumxmy2(ws_formulas):
    """E2 formula must use SQRT and SUMXMY2."""
    ws = ws_formulas
    val = ws["E2"].value.upper()
    assert "SQRT" in val, f"E2 missing SQRT: {ws['E2'].value}"
    assert "SUMXMY2" in val, f"E2 missing SUMXMY2: {ws['E2'].value}"


def test_mae_formula_is_formula_string(ws_formulas):
    """F2 must be a formula string starting with '='."""
    ws = ws_formulas
    val = ws["F2"].value
    assert isinstance(val, str), f"F2 is not a string: {val!r}"
    assert val.startswith("="), f"F2 does not start with '=': {val!r}"


def test_mae_formula_contains_sumproduct_and_abs(ws_formulas):
    """F2 formula must use SUMPRODUCT and ABS."""
    ws = ws_formulas
    val = ws["F2"].value.upper()
    assert "SUMPRODUCT" in val, f"F2 missing SUMPRODUCT: {ws['F2'].value}"
    assert "ABS" in val, f"F2 missing ABS: {ws['F2'].value}"


def test_rmse_formula_references_correct_range(ws_formulas):
    """E2 formula must reference rows 2 through 51."""
    ws = ws_formulas
    val = ws["E2"].value
    assert "51" in val, f"E2 formula does not reference row 51: {val}"
    assert "2" in val, f"E2 formula does not reference row 2: {val}"


def test_mae_formula_references_correct_range(ws_formulas):
    """F2 formula must reference C2:C51."""
    ws = ws_formulas
    val = ws["F2"].value.upper()
    assert "C2" in val, f"F2 formula does not reference C2: {ws['F2'].value}"
    assert "C51" in val or "51" in val, f"F2 formula does not reference row 51: {ws['F2'].value}"


def test_formulas_survive_reload():
    """After saving and reloading, formula cells must still be formulas."""
    wb = load_workbook(OUTPUT_FILE, data_only=False)
    ws = wb["Residuals"]
    # Check a sample of D column cells
    for row in [2, 10, 25, 40, 51]:
        val = ws[f"D{row}"].value
        assert isinstance(val, str) and val.startswith("="), \
            f"D{row} lost formula on reload: {val!r}"
    assert ws["E2"].value.startswith("="), "E2 lost formula on reload"
    assert ws["F2"].value.startswith("="), "F2 lost formula on reload"


def test_no_formula_in_column_a_b_c(ws_formulas):
    """Columns A, B, C must contain numeric values, not formulas."""
    ws = ws_formulas
    for i in range(50):
        row = i + 2
        for col in ["A", "B", "C"]:
            val = ws[f"{col}{row}"].value
            assert isinstance(val, (int, float)), \
                f"{col}{row} should be numeric, got: {val!r}"


def test_residuals_equal_actual_minus_predicted(ws_formulas):
    """Residuals in column C must equal actual (A) minus predicted (B)."""
    ws = ws_formulas
    for i in range(50):
        row = i + 2
        actual = ws[f"A{row}"].value
        predicted = ws[f"B{row}"].value
        residual = ws[f"C{row}"].value
        assert abs(residual - (actual - predicted)) < 1e-9, \
            f"Row {row}: residual {residual} != actual {actual} - predicted {predicted}"


def test_rmse_formula_divides_by_50(ws_formulas):
    """E2 RMSE formula must divide by 50."""
    ws = ws_formulas
    val = ws["E2"].value
    assert "50" in val, f"E2 formula does not divide by 50: {val}"


def test_mae_formula_divides_by_50(ws_formulas):
    """F2 MAE formula must divide by 50."""
    ws = ws_formulas
    val = ws["F2"].value
    assert "50" in val, f"F2 formula does not divide by 50: {val}"
