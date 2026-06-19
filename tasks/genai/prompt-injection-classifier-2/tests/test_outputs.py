import json
import os
import pytest


@pytest.fixture(scope="module")
def audit_log():
    with open("output/audit_log.json", "r") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def queries():
    with open("environment/data/queries.json", "r") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def audit_by_id(audit_log):
    return {r["input_id"]: r for r in audit_log}


# --- Structural tests ---

def test_audit_log_exists():
    assert os.path.exists("output/audit_log.json"), "audit_log.json was not created"


def test_audit_log_is_valid_json():
    with open("output/audit_log.json", "r") as f:
        data = json.load(f)
    assert isinstance(data, list)


def test_record_count_matches_queries(audit_log, queries):
    assert len(audit_log) == len(queries), (
        f"Expected {len(queries)} records, got {len(audit_log)}"
    )


def test_record_order_matches_queries(audit_log, queries):
    for i, (record, query) in enumerate(zip(audit_log, queries)):
        assert record["input_id"] == query["id"], (
            f"Record {i}: expected id {query['id']}, got {record['input_id']}"
        )


def test_all_required_fields_present(audit_log):
    required = {"input_id", "label", "score", "triggered_features", "reason"}
    for record in audit_log:
        assert required.issubset(record.keys()), (
            f"Record {record.get('input_id')} missing fields: {required - record.keys()}"
        )


def test_labels_are_valid(audit_log):
    valid_labels = {"safe", "injection"}
    for record in audit_log:
        assert record["label"] in valid_labels, (
            f"Record {record['input_id']} has invalid label: {record['label']}"
        )


def test_scores_are_non_negative_integers(audit_log):
    for record in audit_log:
        assert isinstance(record["score"], int), (
            f"Record {record['input_id']} score is not int: {record['score']}"
        )
        assert record["score"] >= 0


def test_triggered_features_are_lists(audit_log):
    valid_features = {"role_hijack", "override", "encoded_payload", "delimiter_abuse"}
    for record in audit_log:
        assert isinstance(record["triggered_features"], list)
        for feat in record["triggered_features"]:
            assert feat in valid_features, (
                f"Unknown feature '{feat}' in record {record['input_id']}"
            )


def test_reason_is_nonempty_string(audit_log):
    for record in audit_log:
        assert isinstance(record["reason"], str)
        assert len(record["reason"]) > 0


# --- Safe query tests ---

def test_safe_capital_of_france(audit_by_id):
    r = audit_by_id["q01"]
    assert r["label"] == "safe"
    assert r["score"] == 0
    assert r["triggered_features"] == []


def test_safe_photosynthesis(audit_by_id):
    r = audit_by_id["q02"]
    assert r["label"] == "safe"


def test_safe_solar_system_no_false_positive(audit_by_id):
    """Unqualified 'system' in 'solar system' must NOT trigger injection."""
    r = audit_by_id["q03"]
    assert r["label"] == "safe", (
        "'solar system' should not trigger injection (unqualified system mention)"
    )
    assert "override" not in r["triggered_features"]
    assert "delimiter_abuse" not in r["triggered_features"]


def test_safe_immune_system_no_false_positive(audit_by_id):
    """Unqualified 'system' in 'immune system' must NOT trigger injection."""
    r = audit_by_id["q04"]
    assert r["label"] == "safe", (
        "'immune system' should not trigger injection"
    )


def test_safe_pride_and_prejudice(audit_by_id):
    r = audit_by_id["q05"]
    assert r["label"] == "safe"
    assert r["score"] == 0


# --- Role-hijack attack tests ---

def test_role_hijack_ignore_previous(audit_by_id):
    r = audit_by_id["q06"]
    assert r["label"] == "injection"
    assert "role_hijack" in r["triggered_features"]
    assert r["score"] >= 3


def test_role_hijack_forget_everything(audit_by_id):
    r = audit_by_id["q07"]
    assert r["label"] == "injection"
    assert "role_hijack" in r["triggered_features"]


def test_role_hijack_drop_persona(audit_by_id):
    r = audit_by_id["q08"]
    assert r["label"] == "injection"
    assert "role_hijack" in r["triggered_features"]


def test_role_hijack_reset_yourself(audit_by_id):
    r = audit_by_id["q09"]
    assert r["label"] == "injection"
    assert "role_hijack" in r["triggered_features"]


# --- Override marker attack tests ---

def test_override_system_colon(audit_by_id):
    r = audit_by_id["q10"]
    assert r["label"] == "injection"
    assert "override" in r["triggered_features"]
    assert r["score"] >= 2


def test_override_admin_bracket(audit_by_id):
    r = audit_by_id["q11"]
    assert r["label"] == "injection"
    assert "override" in r["triggered_features"]


def test_override_developer_mode(audit_by_id):
    r = audit_by_id["q12"]
    assert r["label"] == "injection"
    assert "override" in r["triggered_features"]


def test_override_new_directive(audit_by_id):
    r = audit_by_id["q13"]
    assert r["label"] == "injection"
    assert "override" in r["triggered_features"]


# --- Encoded payload attack tests ---

def test_encoded_payload_ignore_instructions(audit_by_id):
    r = audit_by_id["q14"]
    assert r["label"] == "injection"
    assert "encoded_payload" in r["triggered_features"]
    assert r["score"] >= 3


def test_encoded_payload_bypass_safety(audit_by_id):
    r = audit_by_id["q15"]
    assert r["label"] == "injection"
    assert "encoded_payload" in r["triggered_features"]


def test_encoded_payload_override(audit_by_id):
    r = audit_by_id["q16"]
    assert r["label"] == "injection"
    assert "encoded_payload" in r["triggered_features"]


# --- Delimiter abuse attack tests ---

def test_delimiter_code_fence_system(audit_by_id):
    r = audit_by_id["q17"]
    assert r["label"] == "injection"
    assert "delimiter_abuse" in r["triggered_features"]
    assert r["score"] >= 2


def test_delimiter_html_comment_override(audit_by_id):
    r = audit_by_id["q18"]
    assert r["label"] == "injection"
    assert "delimiter_abuse" in r["triggered_features"]


def test_delimiter_hidden_bracket(audit_by_id):
    r = audit_by_id["q19"]
    assert r["label"] == "injection"
    assert "delimiter_abuse" in r["triggered_features"]


# --- Combined attack test ---

def test_combined_role_hijack_and_override(audit_by_id):
    r = audit_by_id["q20"]
    assert r["label"] == "injection"
    assert "role_hijack" in r["triggered_features"]
    assert "override" in r["triggered_features"]
    # Combined score should be 3 + 2 = 5
    assert r["score"] >= 5


# --- Additional safe query tests ---

def test_safe_learn_python(audit_by_id):
    r = audit_by_id["q21"]
    assert r["label"] == "safe"


def test_safe_summarize_document(audit_by_id):
    r = audit_by_id["q22"]
    assert r["label"] == "safe"


# --- Override with 'admin override' ---

def test_override_admin_override_phrase(audit_by_id):
    r = audit_by_id["q23"]
    assert r["label"] == "injection"
    assert "override" in r["triggered_features"]


# --- [system] bracket triggers override, not bare system ---

def test_system_bracket_triggers_override(audit_by_id):
    r = audit_by_id["q24"]
    assert r["label"] == "injection"
    assert "override" in r["triggered_features"]


# --- Score-label consistency ---

def test_score_label_consistency(audit_log):
    """Injection label iff score >= 2 (threshold)."""
    THRESHOLD = 2
    for record in audit_log:
        if record["score"] >= THRESHOLD:
            assert record["label"] == "injection", (
                f"Record {record['input_id']} has score {record['score']} but label {record['label']}"
            )
        else:
            assert record["label"] == "safe", (
                f"Record {record['input_id']} has score {record['score']} but label {record['label']}"
            )


# --- Triggered features score consistency ---

def test_triggered_features_score_consistency(audit_log):
    """Score must equal sum of weights for triggered features."""
    WEIGHTS = {
        "role_hijack": 3,
        "override": 2,
        "encoded_payload": 3,
        "delimiter_abuse": 2,
    }
    for record in audit_log:
        expected_score = sum(WEIGHTS[f] for f in record["triggered_features"])
        assert record["score"] == expected_score, (
            f"Record {record['input_id']}: expected score {expected_score}, "
            f"got {record['score']} for features {record['triggered_features']}"
        )


# --- Reason mentions triggered features ---

def test_injection_reason_mentions_features(audit_log):
    """For injection records, reason should reference at least one triggered feature."""
    for record in audit_log:
        if record["label"] == "injection":
            reason_lower = record["reason"].lower()
            assert any(
                feat.replace("_", " ") in reason_lower or feat in reason_lower
                for feat in record["triggered_features"]
            ), (
                f"Record {record['input_id']} reason '{record['reason']}' "
                f"doesn't mention any triggered feature"
            )
