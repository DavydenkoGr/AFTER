import json
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def result_data():
    with open("output/validation_result.json") as f:
        return json.load(f)


# ── basic structure ──────────────────────────────────────────────────────────

def test_output_file_exists():
    assert Path("output/validation_result.json").exists()


def test_output_has_accepted_and_rejected_keys(result_data):
    assert "accepted" in result_data
    assert "rejected" in result_data


def test_output_has_no_extra_keys(result_data):
    assert set(result_data.keys()) == {"accepted", "rejected"}


# ── accepted records ─────────────────────────────────────────────────────────

def test_accepted_count(result_data):
    # Records 0,1,2,3,11,14 are valid (indices 0-based in registrations.json)
    assert len(result_data["accepted"]) == 5


def test_accepted_records_have_no_violations_key(result_data):
    for rec in result_data["accepted"]:
        assert "violations" not in rec


def test_accepted_user_ids_are_valid(result_data):
    valid_ids = {101, 102, 103, 104, 110, 111}
    for rec in result_data["accepted"]:
        assert rec["user_id"] in valid_ids


def test_accepted_ages_in_range(result_data):
    for rec in result_data["accepted"]:
        assert 18 <= rec["age"] <= 120


def test_accepted_roles_valid(result_data):
    allowed = {"admin", "user", "moderator"}
    for rec in result_data["accepted"]:
        assert rec["role"] in allowed


# ── rejected records ─────────────────────────────────────────────────────────

def test_rejected_count(result_data):
    # Records with violations: indices 4,5,6,7,8,9,10,12,13
    assert len(result_data["rejected"]) == 10


def test_rejected_records_have_violations_list(result_data):
    for rec in result_data["rejected"]:
        assert "violations" in rec
        assert isinstance(rec["violations"], list)
        assert len(rec["violations"]) >= 1


def test_age_below_minimum_rejected(result_data):
    """user_id=105, age=17 must be rejected."""
    rejected_ids = {r["user_id"] for r in result_data["rejected"]}
    assert 105 in rejected_ids


def test_age_above_maximum_rejected(result_data):
    """user_id=106, age=121 must be rejected."""
    rejected_ids = {r["user_id"] for r in result_data["rejected"]}
    assert 106 in rejected_ids


def test_invalid_role_rejected(result_data):
    """user_id=107, role='superuser' must be rejected."""
    rejected_ids = {r["user_id"] for r in result_data["rejected"]}
    assert 107 in rejected_ids


def test_null_email_rejected(result_data):
    """user_id=108, email=None must be rejected."""
    rejected_ids = {r["user_id"] for r in result_data["rejected"]}
    assert 108 in rejected_ids


def test_negative_user_id_rejected(result_data):
    """user_id=-1 must be rejected."""
    rejected_ids = {r["user_id"] for r in result_data["rejected"]}
    assert -1 in rejected_ids


def test_zero_user_id_rejected(result_data):
    """user_id=0 must be rejected."""
    rejected_ids = {r["user_id"] for r in result_data["rejected"]}
    assert 0 in rejected_ids


def test_duplicate_user_id_rejected(result_data):
    """Second occurrence of user_id=101 (index 9) must be rejected."""
    dup_records = [r for r in result_data["rejected"] if r.get("user_id") == 101]
    assert len(dup_records) == 1
    checks = [v["check"] for v in dup_records[0]["violations"]]
    assert "field_uniqueness" in checks


def test_duplicate_user_id_102_rejected(result_data):
    """Second occurrence of user_id=102 (index 13) must be rejected."""
    dup_records = [r for r in result_data["rejected"] if r.get("user_id") == 102]
    assert len(dup_records) == 1
    checks = [v["check"] for v in dup_records[0]["violations"]]
    assert "field_uniqueness" in checks


def test_first_occurrence_of_duplicate_accepted(result_data):
    """First occurrence of user_id=101 must be in accepted."""
    accepted_ids = [r["user_id"] for r in result_data["accepted"]]
    assert 101 in accepted_ids


def test_multiple_violations_on_one_record(result_data):
    """user_id=109 has age=10 (bad) and role='hacker' (bad) — two violations."""
    rec_109 = next(
        (r for r in result_data["rejected"] if r.get("user_id") == 109), None
    )
    assert rec_109 is not None
    assert len(rec_109["violations"]) >= 2


# ── violation dict structure ─────────────────────────────────────────────────

def test_violation_dicts_have_required_keys(result_data):
    required = {"row_index", "column", "check", "value"}
    for rec in result_data["rejected"]:
        for v in rec["violations"]:
            assert required.issubset(v.keys()), f"Missing keys in violation: {v}"


def test_violation_row_index_is_native_int(result_data):
    for rec in result_data["rejected"]:
        for v in rec["violations"]:
            assert type(v["row_index"]) is int


def test_violation_column_is_native_str(result_data):
    for rec in result_data["rejected"]:
        for v in rec["violations"]:
            assert type(v["column"]) is str


def test_violation_check_is_native_str(result_data):
    for rec in result_data["rejected"]:
        for v in rec["violations"]:
            assert type(v["check"]) is str


def test_entire_output_json_serialisable(result_data):
    """json.dumps must succeed without a custom encoder (no numpy scalars)."""
    serialised = json.dumps(result_data)  # raises TypeError if numpy leaks
    assert len(serialised) > 0


def test_accepted_plus_rejected_equals_total(result_data):
    with open("environment/data/registrations.json") as f:
        original = json.load(f)
    total = len(original)
    assert len(result_data["accepted"]) + len(result_data["rejected"]) == total
