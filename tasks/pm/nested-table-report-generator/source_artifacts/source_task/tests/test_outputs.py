"""Tests for the nested table report generator solution."""

import subprocess
import sys
import os
import re
import pytest
from docx import Document


@pytest.fixture(scope='module', autouse=True)
def run_solution():
    """Run solution.py once before all tests."""
    result = subprocess.run(
        [sys.executable, '_solve.py'],
        capture_output=True,
        text=True
    )
    assert result.returncode == 0, f"solution.py failed: {result.stderr}"
    yield


@pytest.fixture(scope='module')
def doc():
    """Load the generated report.docx."""
    return Document('report.docx')


def test_output_file_exists():
    """report.docx must exist in current directory."""
    assert os.path.exists('report.docx'), 'report.docx was not created'


def test_output_file_is_valid_docx():
    """report.docx must be a valid .docx file."""
    doc = Document('report.docx')
    assert doc is not None


def test_outer_table_exists(doc):
    """Document must contain at least one table (the outer table)."""
    assert len(doc.tables) >= 1, 'No tables found in document'


def test_outer_table_has_two_rows(doc):
    """Outer table must have exactly 2 rows."""
    outer_table = doc.tables[0]
    assert len(outer_table.rows) == 2, f'Expected 2 rows, got {len(outer_table.rows)}'


def test_outer_table_has_one_column(doc):
    """Outer table must have exactly 1 column."""
    outer_table = doc.tables[0]
    assert len(outer_table.columns) == 1, f'Expected 1 column, got {len(outer_table.columns)}'


def test_engineering_department_heading(doc):
    """First outer cell must contain Engineering department heading."""
    outer_table = doc.tables[0]
    cell = outer_table.rows[0].cells[0]
    all_text = ' '.join(p.text for p in cell.paragraphs)
    assert 'Engineering' in all_text, f'Engineering not found in: {all_text}'


def test_marketing_department_heading(doc):
    """Second outer cell must contain Marketing department heading."""
    outer_table = doc.tables[0]
    cell = outer_table.rows[1].cells[0]
    all_text = ' '.join(p.text for p in cell.paragraphs)
    assert 'Marketing' in all_text, f'Marketing not found in: {all_text}'


def test_each_outer_cell_has_nested_table(doc):
    """Each outer cell must contain exactly one nested table."""
    outer_table = doc.tables[0]
    for i, row in enumerate(outer_table.rows):
        cell = row.cells[0]
        assert len(cell.tables) == 1, f'Row {i} cell has {len(cell.tables)} nested tables, expected 1'


def test_inner_tables_have_two_rows(doc):
    """Each inner table must have exactly 2 rows."""
    outer_table = doc.tables[0]
    for i, row in enumerate(outer_table.rows):
        inner_table = row.cells[0].tables[0]
        assert len(inner_table.rows) == 2, f'Inner table {i} has {len(inner_table.rows)} rows, expected 2'


def test_inner_tables_have_two_columns(doc):
    """Each inner table must have exactly 2 columns."""
    outer_table = doc.tables[0]
    for i, row in enumerate(outer_table.rows):
        inner_table = row.cells[0].tables[0]
        assert len(inner_table.columns) == 2, f'Inner table {i} has {len(inner_table.columns)} columns, expected 2'


def test_inner_table_headers(doc):
    """Inner table header row must contain Name and Salary."""
    outer_table = doc.tables[0]
    for i, row in enumerate(outer_table.rows):
        inner_table = row.cells[0].tables[0]
        header_row = inner_table.rows[0]
        name_text = header_row.cells[0].paragraphs[0].text
        salary_text = header_row.cells[1].paragraphs[0].text
        assert 'Name' in name_text, f'Inner table {i} header[0] missing Name: {name_text}'
        assert 'Salary' in salary_text, f'Inner table {i} header[1] missing Salary: {salary_text}'


def test_alice_johnson_in_engineering(doc):
    """Engineering inner table must contain Alice Johnson."""
    outer_table = doc.tables[0]
    inner_table = outer_table.rows[0].cells[0].tables[0]
    data_row = inner_table.rows[1]
    name_text = data_row.cells[0].paragraphs[0].text
    assert name_text == 'Alice Johnson', f'Expected Alice Johnson, got: {repr(name_text)}'


def test_alice_salary_in_engineering(doc):
    """Engineering inner table must contain salary 95000."""
    outer_table = doc.tables[0]
    inner_table = outer_table.rows[0].cells[0].tables[0]
    data_row = inner_table.rows[1]
    salary_text = data_row.cells[1].paragraphs[0].text
    assert '95000' in salary_text, f'Expected 95000, got: {repr(salary_text)}'


def test_bob_smith_in_marketing(doc):
    """Marketing inner table must contain Bob Smith."""
    outer_table = doc.tables[0]
    inner_table = outer_table.rows[1].cells[0].tables[0]
    data_row = inner_table.rows[1]
    name_text = data_row.cells[0].paragraphs[0].text
    assert name_text == 'Bob Smith', f'Expected Bob Smith, got: {repr(name_text)}'


def test_bob_salary_in_marketing(doc):
    """Marketing inner table must contain salary 72000."""
    outer_table = doc.tables[0]
    inner_table = outer_table.rows[1].cells[0].tables[0]
    data_row = inner_table.rows[1]
    salary_text = data_row.cells[1].paragraphs[0].text
    assert '72000' in salary_text, f'Expected 72000, got: {repr(salary_text)}'


def test_no_placeholder_fragments_remain(doc):
    """No {{...}} fragments must remain anywhere in the document."""
    placeholder_pattern = re.compile(r'\{\{[^}]*\}?')

    def collect_all_text(document):
        texts = []
        # Main paragraphs
        for para in document.paragraphs:
            texts.append(para.text)
        # All tables recursively
        def scan_table(table):
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        texts.append(para.text)
                    for nested in cell.tables:
                        scan_table(nested)
        for table in document.tables:
            scan_table(table)
        return texts

    all_texts = collect_all_text(doc)
    for text in all_texts:
        assert not placeholder_pattern.search(text), f'Placeholder fragment found: {repr(text)}'


def test_no_double_braces_in_any_cell(doc):
    """No cell text should contain '{{' or '}}'."""
    outer_table = doc.tables[0]
    for row_idx, row in enumerate(outer_table.rows):
        for cell in row.cells:
            for para in cell.paragraphs:
                assert '{{' not in para.text, f'{{ found in outer cell row {row_idx}: {para.text}'
                assert '}}' not in para.text, f'}} found in outer cell row {row_idx}: {para.text}'
            for inner_table in cell.tables:
                for inner_row in inner_table.rows:
                    for inner_cell in inner_row.cells:
                        for para in inner_cell.paragraphs:
                            assert '{{' not in para.text, f'{{ found in inner cell: {para.text}'
                            assert '}}' not in para.text, f'}} found in inner cell: {para.text}'


def test_engineering_and_marketing_in_different_rows(doc):
    """Engineering and Marketing must be in different outer rows."""
    outer_table = doc.tables[0]
    row0_text = ' '.join(p.text for p in outer_table.rows[0].cells[0].paragraphs)
    row1_text = ' '.join(p.text for p in outer_table.rows[1].cells[0].paragraphs)
    assert 'Engineering' in row0_text
    assert 'Marketing' in row1_text
    assert 'Marketing' not in row0_text
    assert 'Engineering' not in row1_text


def test_alice_not_in_marketing(doc):
    """Alice Johnson must not appear in the Marketing row."""
    outer_table = doc.tables[0]
    inner_table = outer_table.rows[1].cells[0].tables[0]
    data_row = inner_table.rows[1]
    name_text = data_row.cells[0].paragraphs[0].text
    assert 'Alice' not in name_text, f'Alice found in Marketing: {name_text}'


def test_bob_not_in_engineering(doc):
    """Bob Smith must not appear in the Engineering row."""
    outer_table = doc.tables[0]
    inner_table = outer_table.rows[0].cells[0].tables[0]
    data_row = inner_table.rows[1]
    name_text = data_row.cells[0].paragraphs[0].text
    assert 'Bob' not in name_text, f'Bob found in Engineering: {name_text}'


def test_solution_stdout_mentions_success():
    """Solution stdout should indicate successful creation."""
    result = subprocess.run(
        [sys.executable, '_solve.py'],
        capture_output=True,
        text=True
    )
    assert result.returncode == 0
    assert 'report.docx' in result.stdout.lower() or 'success' in result.stdout.lower() or 'created' in result.stdout.lower()


def test_inner_data_row_name_is_exact_alice(doc):
    """Engineering name cell text must be exactly 'Alice Johnson' (no extra whitespace)."""
    outer_table = doc.tables[0]
    inner_table = outer_table.rows[0].cells[0].tables[0]
    name_text = inner_table.rows[1].cells[0].paragraphs[0].text
    assert name_text.strip() == 'Alice Johnson'


def test_inner_data_row_name_is_exact_bob(doc):
    """Marketing name cell text must be exactly 'Bob Smith' (no extra whitespace)."""
    outer_table = doc.tables[0]
    inner_table = outer_table.rows[1].cells[0].tables[0]
    name_text = inner_table.rows[1].cells[0].paragraphs[0].text
    assert name_text.strip() == 'Bob Smith'
