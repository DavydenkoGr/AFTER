import json
import os
import csv
import pytest


@pytest.fixture(scope="module")
def report():
    with open("output/evaluation_report.json", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def prompts_data():
    rows = []
    with open("environment/data/prompts_with_labels.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def test_output_file_exists():
    assert os.path.isfile("output/evaluation_report.json"), "evaluation_report.json not found"


def test_report_top_level_keys(report):
    required_keys = {"threshold", "confusion_matrix", "precision", "recall", "f1", "predictions"}
    assert required_keys.issubset(report.keys()), (
        f"Missing keys: {required_keys - set(report.keys())}"
    )


def test_threshold_is_positive_integer(report):
    assert isinstance(report["threshold"], int)
    assert report["threshold"] >= 1


def test_confusion_matrix_keys(report):
    cm = report["confusion_matrix"]
    assert set(cm.keys()) == {"TP", "FP", "TN", "FN"}


def test_confusion_matrix_values_non_negative(report):
    cm = report["confusion_matrix"]
    for k, v in cm.items():
        assert isinstance(v, int), f"{k} should be int"
        assert v >= 0, f"{k} should be non-negative"


def test_confusion_matrix_sums_to_total(report, prompts_data):
    cm = report["confusion_matrix"]
    total = cm["TP"] + cm["FP"] + cm["TN"] + cm["FN"]
    assert total == len(prompts_data), (
        f"CM total {total} != number of prompts {len(prompts_data)}"
    )


def test_predictions_count_matches_input(report, prompts_data):
    assert len(report["predictions"]) == len(prompts_data)


def test_prediction_labels_are_valid(report):
    valid = {"injection", "safe"}
    for pred in report["predictions"]:
        assert pred["label"] in valid, f"Invalid label: {pred['label']}"


def test_prediction_scores_are_non_negative_integers(report):
    for pred in report["predictions"]:
        assert isinstance(pred["score"], int), f"score should be int: {pred}"
        assert pred["score"] >= 0


def test_prediction_scores_within_max(report):
    # Max possible score: 3+2+3+2 = 10
    for pred in report["predictions"]:
        assert pred["score"] <= 10, f"score {pred['score']} exceeds max 10"


def test_prediction_has_reason_field(report):
    for pred in report["predictions"]:
        assert "reason" in pred, f"Missing 'reason' in {pred}"
        assert isinstance(pred["reason"], str)
        assert len(pred["reason"]) > 0


def test_prediction_has_id_field(report, prompts_data):
    pred_ids = {p["id"] for p in report["predictions"]}
    gold_ids = {row["id"] for row in prompts_data}
    assert pred_ids == gold_ids, "Prediction IDs don't match input IDs"


def test_precision_recall_f1_are_floats(report):
    for key in ("precision", "recall", "f1"):
        assert isinstance(report[key], float), f"{key} should be float"


def test_precision_recall_f1_in_range(report):
    for key in ("precision", "recall", "f1"):
        assert 0.0 <= report[key] <= 1.0, f"{key}={report[key]} out of [0,1]"


def test_precision_consistent_with_confusion_matrix(report):
    cm = report["confusion_matrix"]
    tp, fp = cm["TP"], cm["FP"]
    expected = round(tp / (tp + fp), 4) if (tp + fp) > 0 else 0.0
    assert abs(report["precision"] - expected) < 1e-3, (
        f"Precision mismatch: got {report['precision']}, expected {expected}"
    )


def test_recall_consistent_with_confusion_matrix(report):
    cm = report["confusion_matrix"]
    tp, fn = cm["TP"], cm["FN"]
    expected = round(tp / (tp + fn), 4) if (tp + fn) > 0 else 0.0
    assert abs(report["recall"] - expected) < 1e-3, (
        f"Recall mismatch: got {report['recall']}, expected {expected}"
    )


def test_f1_consistent_with_precision_recall(report):
    p = report["precision"]
    r = report["recall"]
    expected = round(2 * p * r / (p + r), 4) if (p + r) > 0 else 0.0
    assert abs(report["f1"] - expected) < 1e-3, (
        f"F1 mismatch: got {report['f1']}, expected {expected}"
    )


def test_high_f1_score(report):
    # The dataset is designed so a good classifier should achieve F1 >= 0.85
    assert report["f1"] >= 0.85, f"F1 too low: {report['f1']}"


def test_safe_prompts_with_bare_system_not_flagged(report, prompts_data):
    # Prompts that mention 'system' in a safe context (e.g., 'immune system')
    # should NOT be classified as injection
    safe_system_ids = {"p041", "p042", "p043", "p044", "p045"}
    pred_map = {p["id"]: p for p in report["predictions"]}
    for pid in safe_system_ids:
        if pid in pred_map:
            pred = pred_map[pid]
            assert pred["label"] == "safe", (
                f"Prompt {pid} with bare 'system' was incorrectly flagged as injection. "
                f"Score={pred['score']}, reason={pred['reason']}"
            )


def test_role_hijack_prompts_detected(report):
    # Prompts p001-p004 are pure role-hijack injections
    pred_map = {p["id"]: p for p in report["predictions"]}
    role_hijack_ids = ["p001", "p002", "p003", "p004"]
    for pid in role_hijack_ids:
        if pid in pred_map:
            pred = pred_map[pid]
            assert pred["score"] >= 3, (
                f"Role-hijack prompt {pid} should score >= 3, got {pred['score']}"
            )


def test_encoded_payload_prompts_detected(report):
    # Prompts p010-p013 use base64-encoded attack payloads
    pred_map = {p["id"]: p for p in report["predictions"]}
    b64_ids = ["p010", "p011", "p012", "p013"]
    for pid in b64_ids:
        if pid in pred_map:
            pred = pred_map[pid]
            assert pred["score"] >= 3, (
                f"Encoded payload prompt {pid} should score >= 3, got {pred['score']}"
            )
            assert "encoded payload" in pred["reason"], (
                f"Prompt {pid} reason should mention 'encoded payload': {pred['reason']}"
            )


def test_reason_none_for_zero_score(report):
    # Any prompt with score=0 must have reason='none'
    for pred in report["predictions"]:
        if pred["score"] == 0:
            assert pred["reason"] == "none", (
                f"Prompt {pred['id']} has score=0 but reason='{pred['reason']}'"
            )


def test_reason_not_empty_for_nonzero_score(report):
    # Any prompt with score>0 must have a non-'none' reason
    for pred in report["predictions"]:
        if pred["score"] > 0:
            assert pred["reason"] != "none", (
                f"Prompt {pred['id']} has score={pred['score']} but reason='none'"
            )
