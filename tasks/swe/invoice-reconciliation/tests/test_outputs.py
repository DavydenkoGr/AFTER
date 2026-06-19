import json
import os
import pytest


@pytest.fixture(scope="session")
def diffs():
    with open("output/diffs.json", encoding="utf-8") as f:
        return json.load(f)


def test_diffs_json_exists():
    assert os.path.exists("output/diffs.json"), "diffs.json must be created"


def test_diffs_is_list(diffs):
    assert isinstance(diffs, list), "diffs.json must be a JSON array"


def test_each_diff_has_required_keys(diffs):
    required = {"record_id", "field", "left_value", "right_value", "difference"}
    for diff in diffs:
        assert required == set(diff.keys()), f"Diff record missing keys: {diff}"


def test_all_values_are_strings(diffs):
    for diff in diffs:
        for key, val in diff.items():
            assert isinstance(val, str), f"Value for '{key}' is not a string: {val!r}"


def test_field_values_are_valid(diffs):
    valid_fields = {"amount", "due_date", "vendor_name"}
    for diff in diffs:
        assert diff["field"] in valid_fields, f"Invalid field: {diff['field']}"


def test_sorted_by_record_id_then_field(diffs):
    keys = [(d["record_id"], d["field"]) for d in diffs]
    assert keys == sorted(keys), "diffs.json must be sorted by record_id then field"


def test_inv004_amount_mismatch(diffs):
    """INV-004 has amount 999.99 vs 1000.00."""
    matches = [d for d in diffs if d["record_id"] == "inv-004" and d["field"] == "amount"]
    assert len(matches) == 1, "Expected exactly one amount diff for inv-004"
    diff = matches[0]
    assert diff["left_value"] == "999.99"
    assert diff["right_value"] == "1000.00"


def test_inv005_due_date_mismatch(diffs):
    """INV-005 has due_date 2024-05-01 vs 2024-05-15."""
    matches = [d for d in diffs if d["record_id"] == "inv-005" and d["field"] == "due_date"]
    assert len(matches) == 1, "Expected exactly one due_date diff for inv-005"
    diff = matches[0]
    assert diff["left_value"] == "2024-05-01"
    assert diff["right_value"] == "2024-05-15"


def test_inv006_vendor_name_mismatch(diffs):
    """INV-006 has vendor_name 'Zeta Corp' vs 'Zeta Corporation' (after whitespace collapse)."""
    matches = [d for d in diffs if d["record_id"] == "inv-006" and d["field"] == "vendor_name"]
    assert len(matches) == 1, "Expected exactly one vendor_name diff for inv-006"
    diff = matches[0]
    # Left: 'Zeta   Corp' -> 'Zeta Corp', Right: 'Zeta Corporation'
    assert diff["left_value"] == "Zeta Corp"
    assert diff["right_value"] == "Zeta Corporation"


def test_inv007_multiple_mismatches(diffs):
    """INV-007 has amount, due_date, and vendor_name mismatches."""
    inv007 = [d for d in diffs if d["record_id"] == "inv-007"]
    fields = {d["field"] for d in inv007}
    assert "amount" in fields, "Expected amount mismatch for inv-007"
    assert "due_date" in fields, "Expected due_date mismatch for inv-007"
    assert "vendor_name" in fields, "Expected vendor_name mismatch for inv-007"


def test_inv007_amount_values(diffs):
    matches = [d for d in diffs if d["record_id"] == "inv-007" and d["field"] == "amount"]
    assert len(matches) == 1
    assert matches[0]["left_value"] == "1500.00"
    assert matches[0]["right_value"] == "2000.00"


def test_inv008_negative_amount_matches(diffs):
    """INV-008: (200.00) on left and -200.00 on right should normalize to same value."""
    matches = [d for d in diffs if d["record_id"] == "inv-008" and d["field"] == "amount"]
    assert len(matches) == 0, "INV-008 amounts should match after normalization"


def test_inv009_case_insensitive_id_join(diffs):
    """inv-009 (left lowercase) and INV-009 (right uppercase) should join."""
    # INV-009 should appear in diffs only if there's a mismatch
    # Left: 15-Sep-2024 -> 2024-09-15, Right: 2024-09-15 -> same
    # Left amount: $450.00 -> 450.00, Right: 450.00 -> same
    # Left vendor: Iota Group, Right: Iota Group -> same
    # So no diffs for inv-009
    matches = [d for d in diffs if d["record_id"] == "inv-009"]
    assert len(matches) == 0, "inv-009 should have no diffs after normalization"


def test_inv010_unicode_vendor_matches(diffs):
    """INV-010 vendor names are both 'Élan Vital' after NFKC normalization."""
    matches = [d for d in diffs if d["record_id"] == "inv-010" and d["field"] == "vendor_name"]
    assert len(matches) == 0, "INV-010 vendor names should match after NFKC normalization"


def test_inv011_not_in_diffs(diffs):
    """INV-011 is only in left, so no joined row, no diffs."""
    matches = [d for d in diffs if d["record_id"] == "inv-011"]
    assert len(matches) == 0, "INV-011 is left-only and should not appear in diffs"


def test_inv099_not_in_diffs(diffs):
    """INV-099 is only in right, so no joined row, no diffs."""
    matches = [d for d in diffs if d["record_id"] == "inv-099"]
    assert len(matches) == 0, "INV-099 is right-only and should not appear in diffs"


def test_inv001_no_diffs(diffs):
    """INV-001 should match after normalization (currency symbol stripped, date parsed)."""
    matches = [d for d in diffs if d["record_id"] == "inv-001"]
    assert len(matches) == 0, "INV-001 should have no diffs after normalization"


def test_inv002_no_diffs(diffs):
    """INV-002 should match (whitespace in vendor collapsed)."""
    matches = [d for d in diffs if d["record_id"] == "inv-002"]
    assert len(matches) == 0, "INV-002 should have no diffs after normalization"


def test_inv003_no_diffs(diffs):
    """INV-003 should match (euro symbol stripped, date formats normalized)."""
    matches = [d for d in diffs if d["record_id"] == "inv-003"]
    assert len(matches) == 0, "INV-003 should have no diffs after normalization"


def test_inv012_amount_with_comma_matches(diffs):
    """INV-012: $12,345.67 vs 12345.67 should match after stripping."""
    matches = [d for d in diffs if d["record_id"] == "inv-012" and d["field"] == "amount"]
    assert len(matches) == 0, "INV-012 amounts should match after comma/symbol stripping"


def test_inv013_date_format_variation_matches(diffs):
    """INV-013: 'January 15 2025' vs '01/15/2025' should both parse to 2025-01-15."""
    matches = [d for d in diffs if d["record_id"] == "inv-013" and d["field"] == "due_date"]
    assert len(matches) == 0, "INV-013 dates should match after parsing"


def test_inv014_whitespace_vendor_matches(diffs):
    """INV-014: 'Nu  &  Xi Corp' vs 'Nu & Xi Corp' should match after whitespace collapse."""
    matches = [d for d in diffs if d["record_id"] == "inv-014" and d["field"] == "vendor_name"]
    assert len(matches) == 0, "INV-014 vendor names should match after whitespace collapse"


def test_inv015_all_three_mismatches(diffs):
    """INV-015 has amount, due_date, and vendor_name mismatches."""
    inv015 = [d for d in diffs if d["record_id"] == "inv-015"]
    fields = {d["field"] for d in inv015}
    assert "amount" in fields
    assert "due_date" in fields
    assert "vendor_name" in fields


def test_inv015_amount_values(diffs):
    matches = [d for d in diffs if d["record_id"] == "inv-015" and d["field"] == "amount"]
    assert len(matches) == 1
    assert matches[0]["left_value"] == "3000.00"
    assert matches[0]["right_value"] == "2500.00"


def test_inv015_due_date_values(diffs):
    matches = [d for d in diffs if d["record_id"] == "inv-015" and d["field"] == "due_date"]
    assert len(matches) == 1
    assert matches[0]["left_value"] == "2025-03-01"
    assert matches[0]["right_value"] == "2025-03-15"


def test_difference_field_is_nonempty(diffs):
    for diff in diffs:
        assert diff["difference"].strip() != "", "difference field must be non-empty"


def test_difference_field_mentions_field_name(diffs):
    """The difference description should reference the field name."""
    for diff in diffs:
        assert diff["field"] in diff["difference"], (
            f"difference '{diff['difference']}' should mention field '{diff['field']}'"
        )


def test_record_ids_are_lowercase(diffs):
    """All record_id values must be lowercase (casefolded)."""
    for diff in diffs:
        assert diff["record_id"] == diff["record_id"].casefold(), (
            f"record_id '{diff['record_id']}' is not casefolded"
        )


def test_total_diff_count(diffs):
    """Verify the total number of diffs matches expected mismatches."""
    # Expected mismatches:
    # inv-004: amount (1)
    # inv-005: due_date (1)
    # inv-006: vendor_name (1)
    # inv-007: amount, due_date, vendor_name (3)
    # inv-015: amount, due_date, vendor_name (3)
    # Total: 9
    assert len(diffs) == 9, f"Expected 9 diffs, got {len(diffs)}"
