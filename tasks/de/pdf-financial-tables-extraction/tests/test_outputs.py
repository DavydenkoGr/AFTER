#!/usr/bin/env python3
"""Tests for the PDF financial table extraction pipeline."""

import os
import csv
import duckdb
import pandas as pd


# ── Output file existence ──────────────────────────────────────────────────

def test_duckdb_file_exists():
    assert os.path.exists("output/financial_data.duckdb"), "DuckDB file not created"


def test_summary_csv_exists():
    assert os.path.exists("output/summary.csv"), "summary.csv not created"


# ── DuckDB schema ──────────────────────────────────────────────────────────

def test_table_exists_in_duckdb():
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    tables = con.execute("SHOW TABLES").fetchall()
    con.close()
    table_names = [t[0] for t in tables]
    assert "quarterly_revenue" in table_names


def test_column_names():
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    cols = con.execute("DESCRIBE quarterly_revenue").fetchall()
    con.close()
    col_names = [c[0] for c in cols]
    assert "Company" in col_names
    assert "Q1" in col_names
    assert "Q2" in col_names
    assert "Q3" in col_names
    assert "Q4" in col_names
    assert "Annual Total" in col_names


def test_numeric_column_types():
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    cols = con.execute("DESCRIBE quarterly_revenue").fetchall()
    con.close()
    type_map = {c[0]: c[1] for c in cols}
    for numeric_col in ["Q1", "Q2", "Q3", "Q4", "Annual Total"]:
        assert "DOUBLE" in type_map[numeric_col].upper() or "FLOAT" in type_map[numeric_col].upper(), \
            f"{numeric_col} should be a numeric type, got {type_map[numeric_col]}"


def test_company_column_is_varchar():
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    cols = con.execute("DESCRIBE quarterly_revenue").fetchall()
    con.close()
    type_map = {c[0]: c[1] for c in cols}
    assert "VARCHAR" in type_map["Company"].upper() or "TEXT" in type_map["Company"].upper()


# ── Row count ──────────────────────────────────────────────────────────────

def test_row_count_is_15():
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    count = con.execute("SELECT COUNT(*) FROM quarterly_revenue").fetchone()[0]
    con.close()
    assert count == 15, f"Expected 15 rows, got {count}"


def test_no_null_values_in_numeric_cols():
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    for col in ["Q1", "Q2", "Q3", "Q4", "Annual Total"]:
        null_count = con.execute(
            f'SELECT COUNT(*) FROM quarterly_revenue WHERE "{col}" IS NULL'
        ).fetchone()[0]
        con.close()
        assert null_count == 0, f"Column {col} has NULL values"
        con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    con.close()


def test_no_null_company_values():
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    null_count = con.execute(
        "SELECT COUNT(*) FROM quarterly_revenue WHERE Company IS NULL OR Company = ''"
    ).fetchone()[0]
    con.close()
    assert null_count == 0


# ── Data correctness ───────────────────────────────────────────────────────

def test_company_names_match_ground_truth():
    """All 15 company names from ground truth must appear in the DB."""
    with open("tests/.ground_truth.csv", newline="") as f:
        reader = csv.DictReader(f)
        expected_companies = {row["Company"] for row in reader}

    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    actual_companies = {
        r[0] for r in con.execute("SELECT Company FROM quarterly_revenue").fetchall()
    }
    con.close()
    assert expected_companies == actual_companies


def test_q1_values_match_ground_truth():
    """Q1 values in DB must match ground truth within floating-point tolerance."""
    with open("tests/.ground_truth.csv", newline="") as f:
        reader = csv.DictReader(f)
        gt = {row["Company"]: float(row["Q1"]) for row in reader}

    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    actual = {
        r[0]: r[1]
        for r in con.execute("SELECT Company, Q1 FROM quarterly_revenue").fetchall()
    }
    con.close()

    for company, expected_q1 in gt.items():
        assert abs(actual[company] - expected_q1) < 0.01, \
            f"Q1 mismatch for {company}: expected {expected_q1}, got {actual[company]}"


def test_annual_total_equals_sum_of_quarters():
    """Annual Total should equal Q1+Q2+Q3+Q4 for every row."""
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    rows = con.execute(
        'SELECT Company, Q1, Q2, Q3, Q4, "Annual Total" FROM quarterly_revenue'
    ).fetchall()
    con.close()

    for row in rows:
        company, q1, q2, q3, q4, annual = row
        expected = round(q1 + q2 + q3 + q4, 2)
        assert abs(annual - expected) < 0.05, \
            f"Annual Total mismatch for {company}: {annual} != {expected}"


def test_no_header_rows_in_data():
    """The string 'Company' must not appear as a value in the Company column."""
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    count = con.execute(
        "SELECT COUNT(*) FROM quarterly_revenue WHERE Company = 'Company'"
    ).fetchone()[0]
    con.close()
    assert count == 0, "Header row was not deduplicated"


def test_no_footnote_rows_in_data():
    """Rows starting with '*' must not appear in the DB."""
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    count = con.execute(
        "SELECT COUNT(*) FROM quarterly_revenue WHERE Company LIKE '*%'"
    ).fetchone()[0]
    con.close()
    assert count == 0, "Footnote row was not stripped"


# ── Summary CSV ────────────────────────────────────────────────────────────

def test_summary_csv_has_correct_columns():
    with open("output/summary.csv", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
    assert fieldnames is not None
    for col in ["Q1", "Q2", "Q3", "Q4", "Annual Total"]:
        assert col in fieldnames, f"{col} missing from summary.csv"


def test_summary_csv_has_one_data_row():
    with open("output/summary.csv", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1, f"Expected 1 data row in summary.csv, got {len(rows)}"


def test_summary_q1_matches_db_sum():
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    db_sum = con.execute("SELECT SUM(Q1) FROM quarterly_revenue").fetchone()[0]
    con.close()

    with open("output/summary.csv", newline="") as f:
        reader = csv.DictReader(f)
        row = next(reader)
    csv_sum = float(row["Q1"])

    assert abs(csv_sum - round(db_sum, 2)) < 0.01, \
        f"Summary Q1 sum {csv_sum} != DB sum {db_sum}"


def test_summary_annual_total_matches_db_sum():
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    db_sum = con.execute('SELECT SUM("Annual Total") FROM quarterly_revenue').fetchone()[0]
    con.close()

    with open("output/summary.csv", newline="") as f:
        reader = csv.DictReader(f)
        row = next(reader)
    csv_sum = float(row["Annual Total"])

    assert abs(csv_sum - round(db_sum, 2)) < 0.01, \
        f"Summary Annual Total {csv_sum} != DB sum {db_sum}"


def test_summary_values_are_rounded_to_2dp():
    with open("output/summary.csv", newline="") as f:
        reader = csv.DictReader(f)
        row = next(reader)
    for col in ["Q1", "Q2", "Q3", "Q4", "Annual Total"]:
        val_str = row[col]
        # Check it has at most 2 decimal places
        if "." in val_str:
            decimals = len(val_str.split(".")[1])
            assert decimals <= 2, f"{col} value {val_str} has more than 2 decimal places"


def test_all_q1_values_are_positive():
    con = duckdb.connect("output/financial_data.duckdb", read_only=True)
    count = con.execute("SELECT COUNT(*) FROM quarterly_revenue WHERE Q1 <= 0").fetchone()[0]
    con.close()
    assert count == 0, "Some Q1 values are non-positive"
