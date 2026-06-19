import json
import os


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_cleaned_dataset():
    records = []
    with open("output/cleaned_dataset.jsonl", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def load_audit_report():
    with open("output/audit_report.json", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# 1. Output files exist
# ---------------------------------------------------------------------------

def test_cleaned_dataset_file_exists():
    assert os.path.isfile("output/cleaned_dataset.jsonl"), "cleaned_dataset.jsonl not found"


def test_audit_report_file_exists():
    assert os.path.isfile("output/audit_report.json"), "audit_report.json not found"


# ---------------------------------------------------------------------------
# 2. JSONL structure
# ---------------------------------------------------------------------------

def test_cleaned_dataset_is_valid_jsonl():
    records = load_cleaned_dataset()
    assert len(records) > 0


def test_cleaned_dataset_has_required_fields():
    records = load_cleaned_dataset()
    for rec in records:
        assert "id" in rec
        assert "question" in rec
        assert "answer" in rec


def test_cleaned_dataset_record_count_matches_audit():
    records = load_cleaned_dataset()
    audit = load_audit_report()
    assert len(records) == audit["total_records"]


# ---------------------------------------------------------------------------
# 3. Audit report structure
# ---------------------------------------------------------------------------

def test_audit_report_top_level_keys():
    audit = load_audit_report()
    assert "total_records" in audit
    assert "flagged_record_ids" in audit
    assert "pii_summary" in audit
    assert "record_details" in audit


def test_audit_total_records_is_positive():
    audit = load_audit_report()
    assert audit["total_records"] >= 12


def test_audit_flagged_ids_are_subset_of_all_ids():
    records = load_cleaned_dataset()
    audit = load_audit_report()
    all_ids = {r["id"] for r in records}
    for fid in audit["flagged_record_ids"]:
        assert fid in all_ids, f"{fid} not in dataset"


def test_record_details_match_flagged_ids():
    audit = load_audit_report()
    detail_ids = {d["id"] for d in audit["record_details"]}
    flagged_set = set(audit["flagged_record_ids"])
    assert detail_ids == flagged_set


# ---------------------------------------------------------------------------
# 4. PII masking correctness — SSN
# ---------------------------------------------------------------------------

def test_ssn_masked_in_cleaned_dataset():
    """No raw SSN pattern should survive in any cleaned record."""
    import re
    ssn_pat = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
    records = load_cleaned_dataset()
    for rec in records:
        assert not ssn_pat.search(rec["question"]), f"SSN found in question of {rec['id']}"
        assert not ssn_pat.search(rec["answer"]), f"SSN found in answer of {rec['id']}"


def test_ssn_label_token_present_where_expected():
    """Records that had SSNs must contain [SSN] tokens."""
    audit = load_audit_report()
    records = {r["id"]: r for r in load_cleaned_dataset()}
    for detail in audit["record_details"]:
        ssn_instances = [i for i in detail["pii_instances"] if i["type"] == "[SSN]"]
        rec = records[detail["id"]]
        for inst in ssn_instances:
            field_text = rec[inst["field"]]
            assert "[SSN]" in field_text, (
                f"[SSN] token missing in {inst['field']} of {detail['id']}"
            )


# ---------------------------------------------------------------------------
# 5. SSN not consumed by PHONE (ordering correctness)
# ---------------------------------------------------------------------------

def test_ssn_not_labeled_as_phone():
    """SSN-shaped strings must be reported as [SSN], never as [PHONE]."""
    audit = load_audit_report()
    for detail in audit["record_details"]:
        for inst in detail["pii_instances"]:
            import re
            if re.fullmatch(r"\d{3}-\d{2}-\d{4}", inst["span"]):
                assert inst["type"] == "[SSN]", (
                    f"SSN span {inst['span']} labeled as {inst['type']} in {detail['id']}"
                )


# ---------------------------------------------------------------------------
# 6. EMAIL masking
# ---------------------------------------------------------------------------

def test_email_masked_in_cleaned_dataset():
    import re
    email_pat = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    records = load_cleaned_dataset()
    for rec in records:
        assert not email_pat.search(rec["question"]), f"EMAIL found in question of {rec['id']}"
        assert not email_pat.search(rec["answer"]), f"EMAIL found in answer of {rec['id']}"


def test_email_instances_counted_in_summary():
    audit = load_audit_report()
    # We know the inline dataset has emails; summary must have [EMAIL]
    assert "[EMAIL]" in audit["pii_summary"]
    assert audit["pii_summary"]["[EMAIL]"] >= 1


# ---------------------------------------------------------------------------
# 7. PHONE masking
# ---------------------------------------------------------------------------

def test_phone_instances_counted_in_summary():
    audit = load_audit_report()
    assert "[PHONE]" in audit["pii_summary"]
    assert audit["pii_summary"]["[PHONE]"] >= 1


# ---------------------------------------------------------------------------
# 8. Credit card masking
# ---------------------------------------------------------------------------

def test_credit_card_instances_counted_in_summary():
    audit = load_audit_report()
    assert "[CREDIT_CARD]" in audit["pii_summary"]
    assert audit["pii_summary"]["[CREDIT_CARD]"] >= 1


# ---------------------------------------------------------------------------
# 9. Clean records not flagged
# ---------------------------------------------------------------------------

def test_clean_records_not_in_flagged_list():
    """Records with no PII must not appear in flagged_record_ids."""
    import re
    audit = load_audit_report()
    records = load_cleaned_dataset()
    # A record is 'clean' if neither field contains any label token
    label_tokens = {"[SSN]", "[CREDIT_CARD]", "[EMAIL]", "[PHONE]"}
    flagged_set = set(audit["flagged_record_ids"])
    for rec in records:
        has_token = any(
            tok in rec["question"] or tok in rec["answer"]
            for tok in label_tokens
        )
        if not has_token:
            assert rec["id"] not in flagged_set, (
                f"Clean record {rec['id']} incorrectly flagged"
            )


# ---------------------------------------------------------------------------
# 10. Instance-level counts vs record-level
# ---------------------------------------------------------------------------

def test_pii_summary_counts_instances_not_records():
    """Total instances in pii_summary must equal sum of all pii_instances lists."""
    audit = load_audit_report()
    total_from_details = sum(
        len(d["pii_instances"]) for d in audit["record_details"]
    )
    total_from_summary = sum(audit["pii_summary"].values())
    assert total_from_summary == total_from_details, (
        f"Summary total {total_from_summary} != detail total {total_from_details}"
    )


# ---------------------------------------------------------------------------
# 11. No zero-count entries in pii_summary
# ---------------------------------------------------------------------------

def test_pii_summary_no_zero_counts():
    audit = load_audit_report()
    for ptype, count in audit["pii_summary"].items():
        assert count > 0, f"{ptype} has zero count in pii_summary"


# ---------------------------------------------------------------------------
# 12. record_details pii_instances have required sub-fields
# ---------------------------------------------------------------------------

def test_record_details_instance_fields():
    audit = load_audit_report()
    for detail in audit["record_details"]:
        assert "id" in detail
        assert "pii_instances" in detail
        for inst in detail["pii_instances"]:
            assert "field" in inst
            assert "type" in inst
            assert "span" in inst
            assert inst["field"] in ("question", "answer")


# ---------------------------------------------------------------------------
# 13. Span text is non-empty
# ---------------------------------------------------------------------------

def test_span_text_non_empty():
    audit = load_audit_report()
    for detail in audit["record_details"]:
        for inst in detail["pii_instances"]:
            assert len(inst["span"]) > 0, (
                f"Empty span in {detail['id']} {inst['field']}"
            )


# ---------------------------------------------------------------------------
# 14. SSN count in summary matches actual SSN instances in details
# ---------------------------------------------------------------------------

def test_ssn_summary_count_matches_details():
    audit = load_audit_report()
    ssn_from_details = sum(
        1
        for d in audit["record_details"]
        for i in d["pii_instances"]
        if i["type"] == "[SSN]"
    )
    ssn_from_summary = audit["pii_summary"].get("[SSN]", 0)
    assert ssn_from_summary == ssn_from_details
