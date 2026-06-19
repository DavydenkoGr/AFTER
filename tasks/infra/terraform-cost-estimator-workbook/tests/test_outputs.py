import pytest
from openpyxl import load_workbook
from openpyxl.styles import Font


@pytest.fixture(scope='module')
def wb():
    return load_workbook('output/terraform_costs.xlsx', data_only=False)


# --- Sheet structure tests ---

def test_workbook_has_exactly_four_sheets(wb):
    assert len(wb.sheetnames) == 4


def test_sheet_order(wb):
    assert wb.sheetnames == ['Compute', 'Networking', 'Storage', 'Summary']


def test_compute_sheet_exists(wb):
    assert 'Compute' in wb.sheetnames


def test_networking_sheet_exists(wb):
    assert 'Networking' in wb.sheetnames


def test_storage_sheet_exists(wb):
    assert 'Storage' in wb.sheetnames


def test_summary_sheet_exists(wb):
    assert 'Summary' in wb.sheetnames


# --- Header tests ---

def test_compute_headers(wb):
    ws = wb['Compute']
    assert ws['A1'].value == 'Item'
    assert ws['B1'].value == 'Unit Cost'
    assert ws['C1'].value == 'Quantity'
    assert ws['D1'].value == 'Line Total'


def test_networking_headers(wb):
    ws = wb['Networking']
    assert ws['A1'].value == 'Item'
    assert ws['B1'].value == 'Unit Cost'
    assert ws['C1'].value == 'Quantity'
    assert ws['D1'].value == 'Line Total'


def test_storage_headers(wb):
    ws = wb['Storage']
    assert ws['A1'].value == 'Item'
    assert ws['B1'].value == 'Unit Cost'
    assert ws['C1'].value == 'Quantity'
    assert ws['D1'].value == 'Line Total'


def test_summary_headers(wb):
    ws = wb['Summary']
    assert ws['A1'].value == 'Module'
    assert ws['B1'].value == 'Total Cost'


# --- Data content tests ---

def test_compute_input_values(wb):
    ws = wb['Compute']
    assert ws['A2'].value == 'EC2 Instance'
    assert abs(ws['B2'].value - 0.096) < 1e-9
    assert ws['C2'].value == 720
    assert ws['A3'].value == 'RDS Instance'
    assert abs(ws['B3'].value - 0.24) < 1e-9
    assert ws['C3'].value == 720
    assert ws['A4'].value == 'Lambda'
    assert abs(ws['B4'].value - 0.0000002) < 1e-12
    assert ws['C4'].value == 1000000


def test_networking_input_values(wb):
    ws = wb['Networking']
    assert ws['A2'].value == 'Load Balancer'
    assert abs(ws['B2'].value - 0.025) < 1e-9
    assert ws['C2'].value == 720
    assert ws['A3'].value == 'Data Transfer'
    assert abs(ws['B3'].value - 0.09) < 1e-9
    assert ws['C3'].value == 500
    assert ws['A4'].value == 'CloudFront'
    assert abs(ws['B4'].value - 0.0085) < 1e-9
    assert ws['C4'].value == 1000


def test_storage_input_values(wb):
    ws = wb['Storage']
    assert ws['A2'].value == 'S3 Standard'
    assert abs(ws['B2'].value - 0.023) < 1e-9
    assert ws['C2'].value == 1000
    assert ws['A3'].value == 'EBS Volume'
    assert abs(ws['B3'].value - 0.10) < 1e-9
    assert ws['C3'].value == 500
    assert ws['A4'].value == 'Glacier'
    assert abs(ws['B4'].value - 0.004) < 1e-9
    assert ws['C4'].value == 2000


# --- Formula tests ---

def test_compute_line_total_formulas(wb):
    ws = wb['Compute']
    for row in range(2, 5):
        val = ws[f'D{row}'].value
        assert isinstance(val, str) and val.startswith('='), \
            f'D{row} should be a formula, got {val!r}'
        # Should multiply B and C of same row
        assert f'B{row}' in val and f'C{row}' in val, \
            f'D{row} formula should reference B{row} and C{row}, got {val!r}'


def test_compute_module_total_formula(wb):
    ws = wb['Compute']
    val = ws['D5'].value
    assert isinstance(val, str) and val.startswith('='), \
        f'D5 should be a formula, got {val!r}'
    assert 'D2' in val and 'D4' in val, \
        f'D5 should sum D2:D4, got {val!r}'


def test_networking_module_total_formula(wb):
    ws = wb['Networking']
    val = ws['D5'].value
    assert isinstance(val, str) and val.startswith('='), \
        f'D5 should be a formula, got {val!r}'
    assert 'D2' in val and 'D4' in val


def test_storage_module_total_formula(wb):
    ws = wb['Storage']
    val = ws['D5'].value
    assert isinstance(val, str) and val.startswith('='), \
        f'D5 should be a formula, got {val!r}'
    assert 'D2' in val and 'D4' in val


def test_summary_cross_sheet_formulas(wb):
    ws = wb['Summary']
    assert ws['A2'].value == 'Compute'
    assert ws['A3'].value == 'Networking'
    assert ws['A4'].value == 'Storage'
    assert ws['A5'].value == 'Grand Total'

    b2 = ws['B2'].value
    assert isinstance(b2, str) and b2.startswith('='), f'B2 should be formula, got {b2!r}'
    assert 'Compute' in b2 and 'D5' in b2, f'B2 should reference Compute!D5, got {b2!r}'

    b3 = ws['B3'].value
    assert isinstance(b3, str) and b3.startswith('='), f'B3 should be formula, got {b3!r}'
    assert 'Networking' in b3 and 'D5' in b3, f'B3 should reference Networking!D5, got {b3!r}'

    b4 = ws['B4'].value
    assert isinstance(b4, str) and b4.startswith('='), f'B4 should be formula, got {b4!r}'
    assert 'Storage' in b4 and 'D5' in b4, f'B4 should reference Storage!D5, got {b4!r}'

    b5 = ws['B5'].value
    assert isinstance(b5, str) and b5.startswith('='), f'B5 should be formula, got {b5!r}'
    assert 'B2' in b5 and 'B4' in b5, f'B5 should sum B2:B4, got {b5!r}'


def _get_rgb(cell):
    """Return the RGB portion of a cell's font color, stripping alpha if present."""
    if cell.font and cell.font.color:
        rgb = cell.font.color.rgb
        if rgb and len(rgb) == 8:
            # Strip alpha channel prefix (first 2 hex chars)
            return rgb[2:]
        return rgb
    return None


# --- Font color tests ---

def test_input_cells_have_blue_font(wb):
    """Unit cost and quantity input cells must have blue font."""
    for sheet_name in ['Compute', 'Networking', 'Storage']:
        ws = wb[sheet_name]
        for row in range(2, 5):
            for col in ['B', 'C']:
                cell = ws[f'{col}{row}']
                rgb = _get_rgb(cell)
                assert rgb == '0000FF', \
                    f'{sheet_name}!{col}{row} should have blue font (0000FF), got {rgb!r}'


def test_formula_cells_have_black_font_module_sheets(wb):
    """Formula cells in module sheets (column D) must have black font."""
    for sheet_name in ['Compute', 'Networking', 'Storage']:
        ws = wb[sheet_name]
        for row in range(2, 6):
            cell = ws[f'D{row}']
            rgb = _get_rgb(cell)
            assert rgb == '000000', \
                f'{sheet_name}!D{row} should have black font (000000), got {rgb!r}'


def test_formula_cells_have_black_font_summary(wb):
    """Formula cells in Summary sheet (column B rows 2-5) must have black font."""
    ws = wb['Summary']
    for row in range(2, 6):
        cell = ws[f'B{row}']
        rgb = _get_rgb(cell)
        assert rgb == '000000', \
            f'Summary!B{row} should have black font (000000), got {rgb!r}'


# --- Number format tests ---

def test_number_format_on_input_cells(wb):
    expected_fmt = '#,##0.00;(#,##0.00);-'
    for sheet_name in ['Compute', 'Networking', 'Storage']:
        ws = wb[sheet_name]
        for row in range(2, 5):
            for col in ['B', 'C']:
                cell = ws[f'{col}{row}']
                assert cell.number_format == expected_fmt, \
                    f'{sheet_name}!{col}{row} number_format should be {expected_fmt!r}, got {cell.number_format!r}'


def test_number_format_on_formula_cells_module_sheets(wb):
    expected_fmt = '#,##0.00;(#,##0.00);-'
    for sheet_name in ['Compute', 'Networking', 'Storage']:
        ws = wb[sheet_name]
        for row in range(2, 6):
            cell = ws[f'D{row}']
            assert cell.number_format == expected_fmt, \
                f'{sheet_name}!D{row} number_format should be {expected_fmt!r}, got {cell.number_format!r}'


def test_number_format_on_summary_formula_cells(wb):
    expected_fmt = '#,##0.00;(#,##0.00);-'
    ws = wb['Summary']
    for row in range(2, 6):
        cell = ws[f'B{row}']
        assert cell.number_format == expected_fmt, \
            f'Summary!B{row} number_format should be {expected_fmt!r}, got {cell.number_format!r}'


# --- Module total label tests ---

def test_module_total_labels(wb):
    for sheet_name in ['Compute', 'Networking', 'Storage']:
        ws = wb[sheet_name]
        assert ws['A5'].value == 'Module Total', \
            f'{sheet_name}!A5 should be "Module Total", got {ws["A5"].value!r}'


# --- File existence test ---

def test_output_file_exists():
    import os
    assert os.path.exists('output/terraform_costs.xlsx'), 'output/terraform_costs.xlsx not found'


# --- Networking line total formulas ---

def test_networking_line_total_formulas(wb):
    ws = wb['Networking']
    for row in range(2, 5):
        val = ws[f'D{row}'].value
        assert isinstance(val, str) and val.startswith('='), \
            f'Networking D{row} should be a formula, got {val!r}'
        assert f'B{row}' in val and f'C{row}' in val


# --- Storage line total formulas ---

def test_storage_line_total_formulas(wb):
    ws = wb['Storage']
    for row in range(2, 5):
        val = ws[f'D{row}'].value
        assert isinstance(val, str) and val.startswith('='), \
            f'Storage D{row} should be a formula, got {val!r}'
        assert f'B{row}' in val and f'C{row}' in val


# --- No pre-computed values in formula cells ---

def test_no_numeric_values_in_formula_cells(wb):
    """Formula cells must not contain pre-computed numeric values."""
    for sheet_name in ['Compute', 'Networking', 'Storage']:
        ws = wb[sheet_name]
        for row in range(2, 6):
            val = ws[f'D{row}'].value
            assert not isinstance(val, (int, float)), \
                f'{sheet_name}!D{row} should be a formula string, not a number: {val!r}'

    summary_ws = wb['Summary']
    for row in range(2, 6):
        val = summary_ws[f'B{row}'].value
        assert not isinstance(val, (int, float)), \
            f'Summary!B{row} should be a formula string, not a number: {val!r}'
