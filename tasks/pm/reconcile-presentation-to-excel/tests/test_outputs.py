from pathlib import Path
import openpyxl
from pptx import Presentation
import pytest

class TestReconciliation:
    """Test suite for presentation-to-spreadsheet reconciliation."""

    def test_output_file_exists(self):
        """Test that reconciled.xlsx output file exists."""
        output_file = Path('output/reconciled.xlsx')
        assert output_file.exists(), "reconciled.xlsx not created"

    def test_output_is_valid_excel(self):
        """Test that reconciled.xlsx is a valid Excel file."""
        output_file = Path('output/reconciled.xlsx')
        try:
            wb = openpyxl.load_workbook(str(output_file))
            assert 'Summary' in wb.sheetnames, "Summary sheet not found"
            wb.close()
        except Exception as e:
            pytest.fail(f"Failed to open reconciled.xlsx: {e}")

    def test_table_exists(self):
        """Test that SummaryTable exists in the workbook."""
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')))
        ws = wb['Summary']
        table_names = list(ws.tables.keys())
        assert 'SummaryTable' in table_names, f"SummaryTable not found. Tables: {table_names}"
        wb.close()

    def test_table_has_correct_columns(self):
        """Test that table has correct column headers."""
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')))
        ws = wb['Summary']
        headers = [ws.cell(1, col).value for col in range(1, 6)]
        expected = ['Item', 'Q1', 'Q2', 'Q3', 'Total']
        assert headers == expected, f"Headers mismatch. Got {headers}, expected {expected}"
        wb.close()

    def test_data_rows_updated(self):
        """Test that data rows from presentation are in Excel."""
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')))
        ws = wb['Summary']

        # Check Product A row (should have updated Q2 value of 160)
        product_a_row = None
        for row in range(2, ws.max_row):
            if ws.cell(row, 1).value == 'Product A':
                product_a_row = row
                break

        assert product_a_row is not None, "Product A not found"
        q2_value = ws.cell(product_a_row, 3).value
        assert q2_value == 160, f"Product A Q2 should be 160, got {q2_value}"
        wb.close()

    def test_new_row_added(self):
        """Test that new Product D row from presentation is in Excel."""
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')))
        ws = wb['Summary']

        # Check for Product D (new row)
        product_d_found = False
        for row in range(2, ws.max_row):
            if ws.cell(row, 1).value == 'Product D':
                product_d_found = True
                q1_val = ws.cell(row, 2).value
                assert q1_val == 150, f"Product D Q1 should be 150, got {q1_val}"
                break

        assert product_d_found, "Product D (new row) not found in Excel"
        wb.close()

    def test_total_formulas_present(self):
        """Test that Total column contains formulas, not just values."""
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')), data_only=False)
        ws = wb['Summary']

        # Check that at least one Total cell has a formula
        formula_found = False
        for row in range(2, ws.max_row):
            cell_value = ws.cell(row, 5).value
            if isinstance(cell_value, str) and cell_value.startswith('='):
                formula_found = True
                # Verify formula structure: should add three quarterly columns
                assert '+' in cell_value, f"Total formula should contain additions. Got: {cell_value}"
                break

        assert formula_found, "No formulas found in Total column"
        wb.close()

    def test_total_formula_correctness(self):
        """Test that Total formulas correctly reference quarterly columns."""
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')), data_only=False)
        ws = wb['Summary']

        # Find Product A and check its Total formula
        for row in range(2, ws.max_row):
            if ws.cell(row, 1).value == 'Product A':
                formula = ws.cell(row, 5).value
                assert isinstance(formula, str) and formula.startswith('='), \
                    f"Product A Total should be a formula, got: {formula}"
                # Should reference B, C, D columns for this row
                assert f'B{row}' in formula and f'C{row}' in formula and f'D{row}' in formula, \
                    f"Formula should reference B{row}, C{row}, D{row}. Got: {formula}"
                break

        wb.close()

    def test_grand_total_row_exists(self):
        """Test that Grand Total row exists."""
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')))
        ws = wb['Summary']

        # Find Grand Total row
        grand_total_found = False
        for row in range(2, ws.max_row + 1):
            if ws.cell(row, 1).value == 'Grand Total':
                grand_total_found = True
                break

        assert grand_total_found, "Grand Total row not found"
        wb.close()

    def test_grand_total_formulas(self):
        """Test that Grand Total row contains SUM formulas."""
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')), data_only=False)
        ws = wb['Summary']

        # Find Grand Total row
        grand_total_row = None
        for row in range(2, ws.max_row + 1):
            if ws.cell(row, 1).value == 'Grand Total':
                grand_total_row = row
                break

        assert grand_total_row is not None, "Grand Total row not found"

        # Check Q1 column (B) has SUM formula
        q1_formula = ws.cell(grand_total_row, 2).value
        assert isinstance(q1_formula, str) and q1_formula.startswith('=SUM'), \
            f"Q1 Grand Total should have SUM formula, got: {q1_formula}"

        # Check Total column (E) has SUM formula
        total_formula = ws.cell(grand_total_row, 5).value
        assert isinstance(total_formula, str) and total_formula.startswith('=SUM'), \
            f"Total Grand Total should have SUM formula, got: {total_formula}"

        wb.close()

    def test_grand_total_formula_range_correctness(self):
        """Test that Grand Total formulas reference correct row ranges."""
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')), data_only=False)
        ws = wb['Summary']

        # Find Grand Total row
        grand_total_row = None
        for row in range(2, ws.max_row + 1):
            if ws.cell(row, 1).value == 'Grand Total':
                grand_total_row = row
                break

        assert grand_total_row is not None, "Grand Total row not found"

        # Check that Q1 formula sums from row 2 to row before Grand Total
        q1_formula = ws.cell(grand_total_row, 2).value
        expected_range = f'B2:B{grand_total_row - 1}'
        assert expected_range in q1_formula, \
            f"Q1 formula should contain {expected_range}, got: {q1_formula}"

        # Check that Total formula sums from row 2 to row before Grand Total
        total_formula = ws.cell(grand_total_row, 5).value
        expected_range = f'E2:E{grand_total_row - 1}'
        assert expected_range in total_formula, \
            f"Total formula should contain {expected_range}, got: {total_formula}"

        wb.close()

    def test_table_ref_updated(self):
        """Test that table reference includes all rows."""
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')))
        ws = wb['Summary']

        table = ws.tables['SummaryTable']
        table_ref = table.ref

        # Parse the ref to get end row
        end_cell = table_ref.split(':')[1]
        end_row = int(''.join(c for c in end_cell if c.isdigit()))

        # Verify end row matches max_row (Grand Total row)
        assert end_row == ws.max_row, \
            f"Table ref end row {end_row} should match max_row {ws.max_row}"

        wb.close()

    def test_all_presentation_items_in_excel(self):
        """Test that all items from presentation are in Excel."""
        # Load presentation
        prs = Presentation(str(Path('environment/data/edited_deck.pptx')))
        slide = prs.slides[0]

        # Find table in presentation
        pres_table = None
        for shape in slide.shapes:
            if shape.has_table:
                pres_table = shape.table
                break

        assert pres_table is not None, "No table in presentation"

        # Extract item names from presentation (skip header and Grand Total)
        pres_items = []
        for row_idx in range(1, len(pres_table.rows) - 1):
            item_name = pres_table.cell(row_idx, 0).text.strip()
            if item_name and item_name != 'Grand Total':
                pres_items.append(item_name)

        # Check all items are in Excel
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')))
        ws = wb['Summary']

        excel_items = []
        for row in range(2, ws.max_row):
            item = ws.cell(row, 1).value
            if item and item != 'Grand Total':
                excel_items.append(item)

        for pres_item in pres_items:
            assert pres_item in excel_items, \
                f"Item '{pres_item}' from presentation not found in Excel. Excel items: {excel_items}"

        wb.close()

    def test_quarterly_values_match(self):
        """Test that quarterly values from presentation match Excel."""
        # Load presentation
        prs = Presentation(str(Path('environment/data/edited_deck.pptx')))
        slide = prs.slides[0]

        pres_table = None
        for shape in slide.shapes:
            if shape.has_table:
                pres_table = shape.table
                break

        # Get Product B values from presentation (row 2, should be unchanged)
        pres_product_b = []
        for col in range(1, 4):  # Q1, Q2, Q3
            val = pres_table.cell(2, col).text.strip()
            pres_product_b.append(int(val))

        # Check in Excel
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')))
        ws = wb['Summary']

        # Find Product B
        for row in range(2, ws.max_row):
            if ws.cell(row, 1).value == 'Product B':
                excel_q1 = ws.cell(row, 2).value
                excel_q2 = ws.cell(row, 3).value
                excel_q3 = ws.cell(row, 4).value

                assert excel_q1 == pres_product_b[0], \
                    f"Product B Q1: Excel {excel_q1} != Presentation {pres_product_b[0]}"
                assert excel_q2 == pres_product_b[1], \
                    f"Product B Q2: Excel {excel_q2} != Presentation {pres_product_b[1]}"
                assert excel_q3 == pres_product_b[2], \
                    f"Product B Q3: Excel {excel_q3} != Presentation {pres_product_b[2]}"
                break

        wb.close()

    def test_no_placeholder_values(self):
        """Test that no placeholder or error values remain in Excel."""
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')))
        ws = wb['Summary']

        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=5):
            for cell in row:
                value = cell.value
                # Check for common placeholder values
                assert value != '???', f"Placeholder '???' found at {cell.coordinate}"
                assert value != 'TODO', f"Placeholder 'TODO' found at {cell.coordinate}"
                assert value != 'UNKNOWN', f"Placeholder 'UNKNOWN' found at {cell.coordinate}"

        wb.close()

    def test_row_count_matches_presentation(self):
        """Test that Excel has same number of data rows as presentation."""
        # Load presentation
        prs = Presentation(str(Path('environment/data/edited_deck.pptx')))
        slide = prs.slides[0]

        pres_table = None
        for shape in slide.shapes:
            if shape.has_table:
                pres_table = shape.table
                break

        # Count presentation data rows (exclude header and Grand Total)
        pres_data_rows = len(pres_table.rows) - 2

        # Count Excel data rows (exclude header and Grand Total)
        wb = openpyxl.load_workbook(str(Path('output/reconciled.xlsx')))
        ws = wb['Summary']

        excel_data_rows = 0
        for row in range(2, ws.max_row):
            if ws.cell(row, 1).value != 'Grand Total':
                excel_data_rows += 1

        assert excel_data_rows == pres_data_rows, \
            f"Row count mismatch: Excel {excel_data_rows} != Presentation {pres_data_rows}"

        wb.close()
