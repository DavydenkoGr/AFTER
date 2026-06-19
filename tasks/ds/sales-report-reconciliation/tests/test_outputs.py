import json
from pathlib import Path


def load_diff_ledger():
    with open("output/diff_ledger.json", encoding="utf-8") as f:
        return json.load(f)


def load_clean_records():
    with open("output/clean_records.json", encoding="utf-8") as f:
        return json.load(f)


# ── File existence ──────────────────────────────────────────────────────────

def test_diff_ledger_file_exists():
    assert Path("output/diff_ledger.json").exists()


def test_clean_records_file_exists():
    assert Path("output/clean_records.json").exists()


# ── JSON validity ───────────────────────────────────────────────────────────

def test_diff_ledger_is_valid_json():
    ledger = load_diff_ledger()
    assert isinstance(ledger, list)


def test_clean_records_is_valid_json():
    clean = load_clean_records()
    assert isinstance(clean, list)


# ── Schema of diff ledger entries ───────────────────────────────────────────

def test_diff_ledger_entry_schema():
    ledger = load_diff_ledger()
    required_keys = {"record_id", "field", "left_value", "right_value", "difference", "left_source", "right_source"}
    for entry in ledger:
        assert required_keys == set(entry.keys()), f"Entry missing keys: {entry}"


def test_diff_ledger_record_id_is_int():
    ledger = load_diff_ledger()
    for entry in ledger:
        assert isinstance(entry["record_id"], int), f"record_id not int: {entry}"


def test_diff_ledger_field_is_valid():
    ledger = load_diff_ledger()
    valid_fields = {"revenue", "close_date", "rep_name", "region"}
    for entry in ledger:
        assert entry["field"] in valid_fields, f"Unknown field: {entry['field']}"


def test_diff_ledger_difference_nonempty():
    ledger = load_diff_ledger()
    for entry in ledger:
        assert isinstance(entry["difference"], str) and len(entry["difference"]) > 0


def test_diff_ledger_source_locations_nonempty():
    ledger = load_diff_ledger()
    for entry in ledger:
        assert isinstance(entry["left_source"], str) and len(entry["left_source"]) > 0
        assert isinstance(entry["right_source"], str) and len(entry["right_source"]) > 0


# ── Known injected mismatches appear in ledger ──────────────────────────────

def test_revenue_mismatch_record2_in_ledger():
    """Record 2: CRM has $1,250.00, Excel has 1250.50 — should be a revenue diff."""
    ledger = load_diff_ledger()
    hits = [e for e in ledger if e["record_id"] == 2 and e["field"] == "revenue"]
    assert len(hits) == 1, "Expected exactly one revenue diff for record 2"


def test_date_mismatch_record4_in_ledger():
    """Record 4: CRM has 04/10/2024, Excel has 2024-05-10 — should be a close_date diff."""
    ledger = load_diff_ledger()
    hits = [e for e in ledger if e["record_id"] == 4 and e["field"] == "close_date"]
    assert len(hits) == 1, "Expected exactly one close_date diff for record 4"


def test_rep_name_mismatch_record6_in_ledger():
    """Record 6: CRM has 'FRANK  LEE', Excel has 'Frank Lee' — should be a rep_name diff."""
    ledger = load_diff_ledger()
    hits = [e for e in ledger if e["record_id"] == 6 and e["field"] == "rep_name"]
    assert len(hits) == 1, "Expected exactly one rep_name diff for record 6"


def test_region_mismatch_record8_in_ledger():
    """Record 8: CRM has 'West', Excel has 'WEST' — should be a region diff."""
    ledger = load_diff_ledger()
    hits = [e for e in ledger if e["record_id"] == 8 and e["field"] == "region"]
    assert len(hits) == 1, "Expected exactly one region diff for record 8"


# ── Revenue normalization correctness ───────────────────────────────────────

def test_revenue_normalized_values_record2():
    """left_value should be '1250.00', right_value should be '1250.50' (normalized Decimal strings)."""
    ledger = load_diff_ledger()
    entry = next(e for e in ledger if e["record_id"] == 2 and e["field"] == "revenue")
    from decimal import Decimal
    assert Decimal(entry["left_value"]) == Decimal("1250.00")
    assert Decimal(entry["right_value"]) == Decimal("1250.50")


def test_revenue_normalized_values_record10():
    """Record 10: CRM has '($500.00)' (negative), Excel has '-500.00' — both normalize to -500."""
    ledger = load_diff_ledger()
    hits = [e for e in ledger if e["record_id"] == 10 and e["field"] == "revenue"]
    # Both sides should normalize to -500.00, so no diff expected
    assert len(hits) == 0, "Record 10 revenue should match after normalization"


# ── Date normalization correctness ──────────────────────────────────────────

def test_date_normalized_to_iso_in_ledger():
    """Dates in ledger must be in YYYY-MM-DD format."""
    import re
    iso_pattern = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    ledger = load_diff_ledger()
    for entry in ledger:
        if entry["field"] == "close_date":
            assert iso_pattern.match(entry["left_value"]), f"left_value not ISO: {entry['left_value']}"
            assert iso_pattern.match(entry["right_value"]), f"right_value not ISO: {entry['right_value']}"


# ── Clean records correctness ───────────────────────────────────────────────

def test_clean_records_are_integers():
    clean = load_clean_records()
    for rid in clean:
        assert isinstance(rid, int)


def test_clean_records_not_in_diff_ledger():
    """No record_id in clean_records should appear in diff_ledger."""
    ledger = load_diff_ledger()
    clean = load_clean_records()
    ledger_ids = {e["record_id"] for e in ledger}
    for rid in clean:
        assert rid not in ledger_ids, f"Record {rid} is both clean and in diff ledger"


def test_diff_records_not_in_clean():
    """No record_id in diff_ledger should appear in clean_records."""
    ledger = load_diff_ledger()
    clean = set(load_clean_records())
    for entry in ledger:
        assert entry["record_id"] not in clean, f"Record {entry['record_id']} is both diffed and clean"


def test_total_records_coverage():
    """Union of clean + diffed record_ids must cover all 10 records."""
    ledger = load_diff_ledger()
    clean = load_clean_records()
    ledger_ids = {e["record_id"] for e in ledger}
    clean_ids = set(clean)
    all_covered = ledger_ids | clean_ids
    assert all_covered == set(range(1, 11)), f"Not all 10 records covered: {all_covered}"


def test_at_least_four_distinct_mismatch_records():
    """At least 4 distinct record_ids must appear in the diff ledger."""
    ledger = load_diff_ledger()
    distinct_ids = {e["record_id"] for e in ledger}
    assert len(distinct_ids) >= 4, f"Only {len(distinct_ids)} distinct mismatch records"


def test_clean_records_no_duplicates():
    clean = load_clean_records()
    assert len(clean) == len(set(clean)), "Duplicate record_ids in clean_records"


def test_source_location_format():
    """Source locations should reference crm and excel."""
    ledger = load_diff_ledger()
    for entry in ledger:
        assert "crm" in entry["left_source"].lower() or "row" in entry["left_source"].lower()
        assert "excel" in entry["right_source"].lower() or "row" in entry["right_source"].lower()


def test_rep_name_whitespace_collapsed_in_ledger():
    """Record 6 rep_name left_value should have single spaces (FRANK LEE not FRANK  LEE)."""
    ledger = load_diff_ledger()
    hits = [e for e in ledger if e["record_id"] == 6 and e["field"] == "rep_name"]
    assert len(hits) == 1
    # After normalization, double space should be collapsed
    assert "  " not in hits[0]["left_value"], "Double space found in normalized rep_name"


def test_region_mismatch_normalized_values_record8():
    """Both sides of record 8 region diff should be non-empty strings."""
    ledger = load_diff_ledger()
    hits = [e for e in ledger if e["record_id"] == 8 and e["field"] == "region"]
    assert len(hits) == 1
    assert len(hits[0]["left_value"]) > 0
    assert len(hits[0]["right_value"]) > 0
    # They must differ
    assert hits[0]["left_value"] != hits[0]["right_value"]
