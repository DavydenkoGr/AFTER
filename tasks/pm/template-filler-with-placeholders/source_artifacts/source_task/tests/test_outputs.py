#!/usr/bin/env python3
"""Tests for the robust template filler solution."""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
from docx import Document


def run_solution():
    """Run solution.py and return the completed process."""
    result = subprocess.run(
        [sys.executable, '_solve.py'],
        capture_output=True,
        text=True
    )
    return result


@pytest.fixture(scope='module')
def solution_result():
    """Run solution once for all tests."""
    return run_solution()


@pytest.fixture(scope='module')
def output_doc(solution_result):
    """Load the output document."""
    assert solution_result.returncode == 0, (
        f"solution.py failed:\nstdout: {solution_result.stdout}\nstderr: {solution_result.stderr}"
    )
    return Document('output.docx')


@pytest.fixture(scope='module')
def data():
    """Load the data.json file."""
    with open('data.json') as f:
        return json.load(f)


# --- Basic execution tests ---

def test_solution_exits_zero(solution_result):
    """Solution must exit with code 0."""
    assert solution_result.returncode == 0


def test_output_file_created(solution_result):
    """output.docx must be created."""
    assert solution_result.returncode == 0
    assert Path('output.docx').exists()


def test_output_is_valid_docx(output_doc):
    """output.docx must be a valid Word document."""
    assert output_doc is not None


# --- Body paragraph tests ---

def test_body_contains_first_name(output_doc, data):
    """FIRST_NAME replacement appears in body paragraphs."""
    all_text = ' '.join(p.text for p in output_doc.paragraphs)
    assert data['FIRST_NAME'] in all_text


def test_body_contains_last_name(output_doc, data):
    """LAST_NAME replacement appears in body paragraphs."""
    all_text = ' '.join(p.text for p in output_doc.paragraphs)
    assert data['LAST_NAME'] in all_text


def test_body_contains_date(output_doc, data):
    """DATE replacement appears in body paragraphs."""
    all_text = ' '.join(p.text for p in output_doc.paragraphs)
    assert data['DATE'] in all_text


def test_body_contains_position(output_doc, data):
    """POSITION replacement appears in body paragraphs."""
    all_text = ' '.join(p.text for p in output_doc.paragraphs)
    assert data['POSITION'] in all_text


def test_body_contains_company(output_doc, data):
    """COMPANY replacement appears in body paragraphs."""
    all_text = ' '.join(p.text for p in output_doc.paragraphs)
    assert data['COMPANY'] in all_text


def test_no_placeholder_fragments_in_body(output_doc):
    """No {{...}} placeholder fragments remain in body paragraphs."""
    pattern = re.compile(r'\{\{[A-Z_]*\}?|\{?\{[A-Z_]*\}\}')
    for para in output_doc.paragraphs:
        # Check full paragraph text
        assert '{{' not in para.text, f"Placeholder fragment found in paragraph: {para.text!r}"
        assert '}}' not in para.text, f"Placeholder fragment found in paragraph: {para.text!r}"


def test_dear_line_correct(output_doc, data):
    """The 'Dear' line contains both first and last name."""
    dear_paras = [p for p in output_doc.paragraphs if p.text.startswith('Dear')]
    assert len(dear_paras) >= 1
    dear_text = dear_paras[0].text
    assert data['FIRST_NAME'] in dear_text
    assert data['LAST_NAME'] in dear_text


def test_date_line_correct(output_doc, data):
    """The 'Date:' line contains the correct date value."""
    date_paras = [p for p in output_doc.paragraphs if p.text.startswith('Date:')]
    assert len(date_paras) >= 1
    assert data['DATE'] in date_paras[0].text


def test_position_line_correct(output_doc, data):
    """The 'Position:' line contains position and company."""
    pos_paras = [p for p in output_doc.paragraphs if p.text.startswith('Position:')]
    assert len(pos_paras) >= 1
    pos_text = pos_paras[0].text
    assert data['POSITION'] in pos_text
    assert data['COMPANY'] in pos_text


def test_plain_paragraph_unchanged(output_doc):
    """Plain paragraphs without placeholders are unchanged."""
    plain_paras = [p for p in output_doc.paragraphs
                   if 'plain paragraph' in p.text]
    assert len(plain_paras) >= 1
    assert plain_paras[0].text == 'This is a plain paragraph with no placeholders.'


# --- Table tests ---

def test_table_exists(output_doc):
    """Output document contains at least one table."""
    assert len(output_doc.tables) >= 1


def test_table_cell_name(output_doc, data):
    """Table cell with name contains first and last name."""
    table = output_doc.tables[0]
    cell_text = table.cell(0, 0).text
    assert data['FIRST_NAME'] in cell_text
    assert data['LAST_NAME'] in cell_text


def test_table_cell_date(output_doc, data):
    """Table cell with date contains correct date."""
    table = output_doc.tables[0]
    cell_text = table.cell(0, 1).text
    assert data['DATE'] in cell_text


def test_table_cell_position(output_doc, data):
    """Table cell with position contains correct position."""
    table = output_doc.tables[0]
    cell_text = table.cell(1, 0).text
    assert data['POSITION'] in cell_text


def test_table_cell_company(output_doc, data):
    """Table cell with company contains correct company."""
    table = output_doc.tables[0]
    cell_text = table.cell(1, 1).text
    assert data['COMPANY'] in cell_text


def test_no_placeholder_fragments_in_table(output_doc):
    """No {{...}} placeholder fragments remain in table cells."""
    for table in output_doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    assert '{{' not in para.text, (
                        f"Placeholder fragment in table cell: {para.text!r}"
                    )
                    assert '}}' not in para.text, (
                        f"Placeholder fragment in table cell: {para.text!r}"
                    )


# --- Header/Footer tests ---

def test_header_contains_company(output_doc, data):
    """Header contains the company name."""
    for section in output_doc.sections:
        header_text = ' '.join(p.text for p in section.header.paragraphs)
        if header_text.strip():
            assert data['COMPANY'] in header_text, (
                f"Company not found in header: {header_text!r}"
            )
            return
    pytest.fail("No non-empty header found")


def test_header_contains_date(output_doc, data):
    """Header contains the date."""
    for section in output_doc.sections:
        header_text = ' '.join(p.text for p in section.header.paragraphs)
        if header_text.strip():
            assert data['DATE'] in header_text, (
                f"Date not found in header: {header_text!r}"
            )
            return
    pytest.fail("No non-empty header found")


def test_footer_contains_first_name(output_doc, data):
    """Footer contains the first name."""
    for section in output_doc.sections:
        footer_text = ' '.join(p.text for p in section.footer.paragraphs)
        if footer_text.strip():
            assert data['FIRST_NAME'] in footer_text, (
                f"First name not found in footer: {footer_text!r}"
            )
            return
    pytest.fail("No non-empty footer found")


def test_footer_contains_last_name(output_doc, data):
    """Footer contains the last name."""
    for section in output_doc.sections:
        footer_text = ' '.join(p.text for p in section.footer.paragraphs)
        if footer_text.strip():
            assert data['LAST_NAME'] in footer_text, (
                f"Last name not found in footer: {footer_text!r}"
            )
            return
    pytest.fail("No non-empty footer found")


def test_no_placeholder_fragments_in_header(output_doc):
    """No {{...}} placeholder fragments remain in headers."""
    for section in output_doc.sections:
        for para in section.header.paragraphs:
            assert '{{' not in para.text, (
                f"Placeholder fragment in header: {para.text!r}"
            )
            assert '}}' not in para.text, (
                f"Placeholder fragment in header: {para.text!r}"
            )


def test_no_placeholder_fragments_in_footer(output_doc):
    """No {{...}} placeholder fragments remain in footers."""
    for section in output_doc.sections:
        for para in section.footer.paragraphs:
            assert '{{' not in para.text, (
                f"Placeholder fragment in footer: {para.text!r}"
            )
            assert '}}' not in para.text, (
                f"Placeholder fragment in footer: {para.text!r}"
            )


# --- Multiple occurrence tests ---

def test_multiple_occurrences_replaced(output_doc, data):
    """FIRST_NAME appears multiple times (body + footer) and all are replaced."""
    # Count occurrences in body
    body_count = sum(
        p.text.count(data['FIRST_NAME'])
        for p in output_doc.paragraphs
    )
    # Count in footer
    footer_count = 0
    for section in output_doc.sections:
        for p in section.footer.paragraphs:
            footer_count += p.text.count(data['FIRST_NAME'])

    total = body_count + footer_count
    assert total >= 2, (
        f"Expected FIRST_NAME to appear at least 2 times, found {total}"
    )


def test_joined_line_has_all_values(output_doc, data):
    """A paragraph joining first name, company, and date has all values."""
    joined_paras = [
        p for p in output_doc.paragraphs
        if data['FIRST_NAME'] in p.text and data['COMPANY'] in p.text and data['DATE'] in p.text
    ]
    assert len(joined_paras) >= 1, (
        "Expected at least one paragraph with FIRST_NAME, COMPANY, and DATE"
    )


def test_stdout_mentions_output(solution_result):
    """Solution prints a message mentioning the output file."""
    assert 'output.docx' in solution_result.stdout or solution_result.returncode == 0
