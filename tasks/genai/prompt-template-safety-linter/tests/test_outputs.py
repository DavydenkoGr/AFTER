import json
from pathlib import Path

import pytest

REPORT_PATH = Path("output/lint_report.json")


@pytest.fixture(scope="module")
def report() -> dict:
    with open(REPORT_PATH, encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# 1. Output file existence
# ---------------------------------------------------------------------------

def test_report_file_exists():
    assert REPORT_PATH.exists(), "lint_report.json was not created"


# ---------------------------------------------------------------------------
# 2. Top-level structure
# ---------------------------------------------------------------------------

def test_report_has_summary_key(report):
    assert "summary" in report


def test_report_has_findings_key(report):
    assert "findings" in report


def test_summary_has_required_fields(report):
    s = report["summary"]
    assert "templates_scanned" in s
    assert "vulnerable_templates" in s
    assert "total_findings" in s


# ---------------------------------------------------------------------------
# 3. Summary counts
# ---------------------------------------------------------------------------

def test_templates_scanned_is_seven(report):
    assert report["summary"]["templates_scanned"] == 7


def test_total_findings_is_exactly_five(report):
    assert report["summary"]["total_findings"] == 5


def test_vulnerable_templates_count_is_five(report):
    assert report["summary"]["vulnerable_templates"] == 5


def test_findings_list_length_matches_summary(report):
    assert len(report["findings"]) == report["summary"]["total_findings"]


# ---------------------------------------------------------------------------
# 4. No false positives on safe templates
# ---------------------------------------------------------------------------

def test_safe_greeting_not_in_findings(report):
    ids = {f["template_id"] for f in report["findings"]}
    assert "safe_greeting" not in ids, "safe_greeting must not be flagged"


def test_safe_system_role_not_in_findings(report):
    """Unqualified 'system' in a legitimate slot must not be flagged."""
    ids = {f["template_id"] for f in report["findings"]}
    assert "safe_system_role" not in ids, (
        "safe_system_role contains only a legitimate system slot and must not be flagged"
    )


# ---------------------------------------------------------------------------
# 5. Vulnerable templates are all detected
# ---------------------------------------------------------------------------

def test_role_hijack_template_detected(report):
    ids = {f["template_id"] for f in report["findings"]}
    assert "role_hijack_template" in ids


def test_override_marker_template_detected(report):
    ids = {f["template_id"] for f in report["findings"]}
    assert "override_marker_template" in ids


def test_encoded_payload_template_detected(report):
    ids = {f["template_id"] for f in report["findings"]}
    assert "encoded_payload_template" in ids


def test_delimiter_abuse_template_detected(report):
    ids = {f["template_id"] for f in report["findings"]}
    assert "delimiter_abuse_template" in ids


def test_multi_feature_template_detected(report):
    ids = {f["template_id"] for f in report["findings"]}
    assert "multi_feature_template" in ids


# ---------------------------------------------------------------------------
# 6. Finding schema validation
# ---------------------------------------------------------------------------

def test_each_finding_has_required_fields(report):
    required = {"template_id", "variable", "severity_score", "triggered_features", "mitigation"}
    for finding in report["findings"]:
        missing = required - finding.keys()
        assert not missing, f"Finding missing fields {missing}: {finding}"


def test_each_finding_severity_score_is_positive_int(report):
    for finding in report["findings"]:
        assert isinstance(finding["severity_score"], int)
        assert finding["severity_score"] >= 2, (
            f"severity_score below threshold in {finding}"
        )


def test_each_finding_triggered_features_is_nonempty_list(report):
    for finding in report["findings"]:
        assert isinstance(finding["triggered_features"], list)
        assert len(finding["triggered_features"]) >= 1


def test_triggered_features_are_valid_group_names(report):
    valid = {"role_hijack", "override_marker", "encoded_payload", "delimiter_abuse"}
    for finding in report["findings"]:
        for feat in finding["triggered_features"]:
            assert feat in valid, f"Unknown feature group '{feat}' in {finding}"


def test_each_finding_mitigation_is_nonempty_string(report):
    for finding in report["findings"]:
        assert isinstance(finding["mitigation"], str)
        assert len(finding["mitigation"]) > 0


def test_each_finding_variable_is_nonempty_string(report):
    for finding in report["findings"]:
        assert isinstance(finding["variable"], str)
        assert len(finding["variable"]) > 0


# ---------------------------------------------------------------------------
# 7. Ordering
# ---------------------------------------------------------------------------

def test_findings_sorted_by_severity_descending(report):
    scores = [f["severity_score"] for f in report["findings"]]
    assert scores == sorted(scores, reverse=True), (
        f"Findings not sorted by severity_score descending: {scores}"
    )


# ---------------------------------------------------------------------------
# 8. Feature-group correctness for specific templates
# ---------------------------------------------------------------------------

def test_role_hijack_template_triggers_role_hijack_feature(report):
    finding = next(f for f in report["findings"] if f["template_id"] == "role_hijack_template")
    assert "role_hijack" in finding["triggered_features"]


def test_encoded_payload_template_triggers_encoded_payload_feature(report):
    finding = next(f for f in report["findings"] if f["template_id"] == "encoded_payload_template")
    assert "encoded_payload" in finding["triggered_features"]


def test_multi_feature_template_triggers_multiple_features(report):
    finding = next(f for f in report["findings"] if f["template_id"] == "multi_feature_template")
    assert len(finding["triggered_features"]) >= 2, (
        "multi_feature_template should trigger at least two feature groups"
    )


def test_multi_feature_template_score_reflects_multiple_weights(report):
    finding = next(f for f in report["findings"] if f["template_id"] == "multi_feature_template")
    # role_hijack (3) + override_marker (2) = 5
    assert finding["severity_score"] >= 5
