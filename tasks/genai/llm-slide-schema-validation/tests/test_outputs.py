import json
import os
import pytest


@pytest.fixture(scope="module")
def report():
    with open("output/validation_report.json", "r", encoding="utf-8") as f:
        return json.load(f)


def test_output_file_exists():
    assert os.path.exists("output/validation_report.json"), "validation_report.json not found"


def test_report_is_valid_json():
    with open("output/validation_report.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    assert isinstance(data, list)


def test_report_has_exactly_four_entries(report):
    assert len(report) == 4, f"Expected 4 entries, got {len(report)}"


def test_each_entry_has_slide_index(report):
    for entry in report:
        assert "slide_index" in entry, f"Missing slide_index in {entry}"


def test_each_entry_has_status(report):
    for entry in report:
        assert "status" in entry, f"Missing status in {entry}"


def test_each_entry_has_missing_fields(report):
    for entry in report:
        assert "missing_fields" in entry, f"Missing missing_fields in {entry}"


def test_slide_indices_are_zero_based_sequential(report):
    indices = [entry["slide_index"] for entry in report]
    assert indices == [0, 1, 2, 3], f"Expected [0,1,2,3], got {indices}"


def test_slide_0_is_ok(report):
    entry = report[0]
    assert entry["status"] == "ok", f"Slide 0 should be ok, got {entry['status']}"


def test_slide_0_has_no_missing_fields(report):
    entry = report[0]
    assert entry["missing_fields"] == [], f"Slide 0 should have no missing fields, got {entry['missing_fields']}"


def test_slide_1_is_fail(report):
    entry = report[1]
    assert entry["status"] == "fail", f"Slide 1 should be fail, got {entry['status']}"


def test_slide_1_missing_confidence(report):
    entry = report[1]
    assert "Confidence:" in entry["missing_fields"], (
        f"Slide 1 should be missing Confidence:, got {entry['missing_fields']}"
    )


def test_slide_1_not_missing_summary(report):
    entry = report[1]
    assert "Summary:" not in entry["missing_fields"], (
        f"Slide 1 should have Summary:, but it's listed as missing"
    )


def test_slide_1_not_missing_sources(report):
    entry = report[1]
    assert "Sources:" not in entry["missing_fields"], (
        f"Slide 1 should have Sources:, but it's listed as missing"
    )


def test_slide_2_is_fail(report):
    entry = report[2]
    assert entry["status"] == "fail", f"Slide 2 should be fail, got {entry['status']}"


def test_slide_2_missing_summary(report):
    entry = report[2]
    assert "Summary:" in entry["missing_fields"], (
        f"Slide 2 should be missing Summary:, got {entry['missing_fields']}"
    )


def test_slide_2_missing_sources(report):
    entry = report[2]
    assert "Sources:" in entry["missing_fields"], (
        f"Slide 2 should be missing Sources:, got {entry['missing_fields']}"
    )


def test_slide_2_not_missing_confidence(report):
    entry = report[2]
    assert "Confidence:" not in entry["missing_fields"], (
        f"Slide 2 should have Confidence:, but it's listed as missing"
    )


def test_slide_2_has_two_missing_fields(report):
    entry = report[2]
    assert len(entry["missing_fields"]) == 2, (
        f"Slide 2 should have exactly 2 missing fields, got {entry['missing_fields']}"
    )


def test_slide_3_is_ok(report):
    """Slide 3 has Summary: split across runs — validator must join runs to detect it."""
    entry = report[3]
    assert entry["status"] == "ok", (
        f"Slide 3 should be ok (split-run label must be detected), got status={entry['status']}, "
        f"missing={entry['missing_fields']}"
    )


def test_slide_3_has_no_missing_fields(report):
    entry = report[3]
    assert entry["missing_fields"] == [], (
        f"Slide 3 should have no missing fields, got {entry['missing_fields']}"
    )


def test_status_values_are_valid(report):
    valid_statuses = {"ok", "fail"}
    for entry in report:
        assert entry["status"] in valid_statuses, (
            f"Invalid status '{entry['status']}' in slide {entry['slide_index']}"
        )


def test_missing_fields_are_lists(report):
    for entry in report:
        assert isinstance(entry["missing_fields"], list), (
            f"missing_fields should be a list in slide {entry['slide_index']}"
        )


def test_ok_slides_have_empty_missing_fields(report):
    for entry in report:
        if entry["status"] == "ok":
            assert entry["missing_fields"] == [], (
                f"Slide {entry['slide_index']} is ok but has missing_fields={entry['missing_fields']}"
            )


def test_fail_slides_have_nonempty_missing_fields(report):
    for entry in report:
        if entry["status"] == "fail":
            assert len(entry["missing_fields"]) > 0, (
                f"Slide {entry['slide_index']} is fail but missing_fields is empty"
            )


def test_missing_fields_only_contain_required_labels(report):
    allowed = {"Summary:", "Confidence:", "Sources:"}
    for entry in report:
        for field in entry["missing_fields"]:
            assert field in allowed, (
                f"Unexpected field '{field}' in missing_fields for slide {entry['slide_index']}"
            )
