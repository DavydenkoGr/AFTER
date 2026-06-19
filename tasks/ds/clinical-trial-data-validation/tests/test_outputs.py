import json
import os
import csv


# ── File existence ──

def test_violations_json_exists():
    assert os.path.isfile("output/violations.json"), "violations.json not found"


def test_clean_data_csv_exists():
    assert os.path.isfile("output/clean_data.csv"), "clean_data.csv not found"


# ── violations.json structure ──

def test_violations_json_is_valid_json():
    with open("output/violations.json") as f:
        data = json.load(f)
    assert isinstance(data, list)


def test_violations_each_has_required_keys():
    with open("output/violations.json") as f:
        violations = json.load(f)
    required = {"row_index", "column", "check", "value"}
    for v in violations:
        assert required.issubset(v.keys()), f"Missing keys in {v}"


def test_violations_row_index_is_native_int():
    with open("output/violations.json") as f:
        violations = json.load(f)
    for v in violations:
        assert isinstance(v["row_index"], int), f"row_index not int: {v}"


def test_violations_value_is_native_type():
    """No numpy scalars — only Python int, float, str, or None."""
    with open("output/violations.json") as f:
        violations = json.load(f)
    allowed = (int, float, str, type(None))
    for v in violations:
        assert isinstance(v["value"], allowed), (
            f"value has unexpected type {type(v['value'])}: {v}"
        )


def test_violations_column_is_string():
    with open("output/violations.json") as f:
        violations = json.load(f)
    for v in violations:
        assert isinstance(v["column"], str)


def test_violations_check_is_string():
    with open("output/violations.json") as f:
        violations = json.load(f)
    for v in violations:
        assert isinstance(v["check"], str)


# ── Specific violation detection ──

def test_age_out_of_range_violations_present():
    """Row 3 (age=-5) and row 4 (age=88) must appear as age violations."""
    with open("output/violations.json") as f:
        violations = json.load(f)
    age_bad_rows = {v["row_index"] for v in violations if v["column"] == "age"}
    assert 3 in age_bad_rows, "Row 3 (age=-5) not flagged"
    assert 4 in age_bad_rows, "Row 4 (age=88) not flagged"


def test_dosage_out_of_range_violations_present():
    """Row 5 (dosage=110.0) and row 7 (dosage=0.0) must appear."""
    with open("output/violations.json") as f:
        violations = json.load(f)
    dosage_bad_rows = {v["row_index"] for v in violations if v["column"] == "dosage_mg"}
    assert 5 in dosage_bad_rows, "Row 5 (dosage=110.0) not flagged"
    assert 7 in dosage_bad_rows, "Row 7 (dosage=0.0) not flagged"


def test_response_score_out_of_range_violations_present():
    """Row 4 (score=11.0) and row 6 (score=-1.0) must appear."""
    with open("output/violations.json") as f:
        violations = json.load(f)
    score_bad_rows = {v["row_index"] for v in violations if v["column"] == "response_score"}
    assert 4 in score_bad_rows, "Row 4 (response_score=11.0) not flagged"
    assert 6 in score_bad_rows, "Row 6 (response_score=-1.0) not flagged"


def test_treatment_arm_invalid_enum_violations_present():
    """Rows 3 ('medium_dose') and 8 ('experimental') must appear."""
    with open("output/violations.json") as f:
        violations = json.load(f)
    arm_bad_rows = {v["row_index"] for v in violations if v["column"] == "treatment_arm"}
    assert 3 in arm_bad_rows, "Row 3 (medium_dose) not flagged"
    assert 8 in arm_bad_rows, "Row 8 (experimental) not flagged"


def test_visit_date_null_violation_present():
    """Row 7 has a null visit_date."""
    with open("output/violations.json") as f:
        violations = json.load(f)
    date_bad_rows = {v["row_index"] for v in violations if v["column"] == "visit_date"}
    assert 7 in date_bad_rows, "Row 7 (null visit_date) not flagged"


def test_patient_id_uniqueness_violation_present():
    """Row 9 is a duplicate of patient_id 1002 (row 1)."""
    with open("output/violations.json") as f:
        violations = json.load(f)
    uniqueness_violations = [
        v for v in violations
        if v["column"] == "patient_id" and v["check"] == "field_uniqueness"
    ]
    assert len(uniqueness_violations) >= 1, "No patient_id uniqueness violation found"
    dup_rows = {v["row_index"] for v in uniqueness_violations}
    assert 9 in dup_rows, "Row 9 (duplicate patient_id 1002) not flagged"


def test_at_least_one_violation_per_bad_row():
    """Every known bad row must appear at least once in violations."""
    with open("output/violations.json") as f:
        violations = json.load(f)
    flagged = {v["row_index"] for v in violations}
    # Known bad rows: 3,4,5,6,7,8,9
    for bad in [3, 4, 5, 6, 7, 8, 9]:
        assert bad in flagged, f"Row {bad} not in violations at all"


def test_multiple_violations_per_row_counted_separately():
    """Row 4 fails age AND response_score — must be two separate entries."""
    with open("output/violations.json") as f:
        violations = json.load(f)
    row4 = [v for v in violations if v["row_index"] == 4]
    cols = {v["column"] for v in row4}
    assert "age" in cols and "response_score" in cols, (
        f"Row 4 should fail both age and response_score; got columns: {cols}"
    )


# ── clean_data.csv ──

def test_clean_data_has_correct_columns():
    with open("output/clean_data.csv") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames
    expected = ["patient_id", "age", "dosage_mg", "response_score", "treatment_arm", "visit_date"]
    assert cols == expected, f"Columns mismatch: {cols}"


def test_clean_data_contains_only_valid_rows():
    """Clean rows must not include any row index that appears in violations."""
    with open("output/violations.json") as f:
        violations = json.load(f)
    bad_rows = {v["row_index"] for v in violations}

    # The full dataset has 10 rows; clean rows are those not in bad_rows
    expected_clean_patient_ids = set()
    all_patient_ids = [1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1002]
    for i, pid in enumerate(all_patient_ids):
        if i not in bad_rows:
            expected_clean_patient_ids.add(pid)

    with open("output/clean_data.csv") as f:
        reader = csv.DictReader(f)
        clean_pids = {int(row["patient_id"]) for row in reader}

    assert clean_pids == expected_clean_patient_ids


def test_clean_data_rows_pass_all_checks():
    """Every row in clean_data.csv must satisfy all schema rules."""
    valid_arms = {"placebo", "low_dose", "high_dose"}
    with open("output/clean_data.csv") as f:
        reader = csv.DictReader(f)
        for row in reader:
            assert int(row["patient_id"]) > 0
            assert 18 <= int(row["age"]) <= 85
            assert 0.5 <= float(row["dosage_mg"]) <= 100.0
            assert 0.0 <= float(row["response_score"]) <= 10.0
            assert row["treatment_arm"] in valid_arms
            assert row["visit_date"] not in ("", None)


def test_clean_data_no_bad_rows_present():
    """Rows 3,4,5,6,7,8,9 must not appear in clean_data (by patient_id)."""
    bad_patient_ids_at_bad_rows = {
        3: 1004,
        4: 1005,
        5: 1006,
        6: 1007,
        7: 1008,
        8: 1009,
        9: 1002,  # duplicate
    }
    with open("output/violations.json") as f:
        violations = json.load(f)
    bad_rows = {v["row_index"] for v in violations}

    with open("output/clean_data.csv") as f:
        reader = csv.DictReader(f)
        clean_rows = list(reader)

    # Row 0 (patient_id=1001), row 1 (patient_id=1002), row 2 (patient_id=1003)
    # should be clean if they have no violations
    clean_pids = {int(r["patient_id"]) for r in clean_rows}
    # None of the bad-row patient_ids that are exclusively bad should appear
    # (1004, 1005, 1006, 1007, 1008, 1009 are each only in one row)
    for pid in [1004, 1005, 1006, 1007, 1008, 1009]:
        assert pid not in clean_pids, f"patient_id {pid} should not be in clean data"


def test_violations_json_not_empty():
    with open("output/violations.json") as f:
        violations = json.load(f)
    assert len(violations) > 0, "violations.json should not be empty"
