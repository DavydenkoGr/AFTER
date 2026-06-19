import json
import math
import os
import pytest


@pytest.fixture(scope="module")
def report():
    with open("output/report.json") as f:
        return json.load(f)


# ── 1. File existence ──────────────────────────────────────────────────────
def test_report_file_exists():
    assert os.path.exists("output/report.json"), "report.json was not created"


# ── 2. Top-level keys ─────────────────────────────────────────────────────
def test_report_top_level_keys(report):
    assert set(report.keys()) == {"per_query", "macro_avg", "K"}


# ── 3. K value ────────────────────────────────────────────────────────────
def test_k_value(report):
    assert report["K"] == 5


# ── 4. Number of queries ──────────────────────────────────────────────────
def test_number_of_queries(report):
    assert len(report["per_query"]) == 5


# ── 5. Per-query keys ─────────────────────────────────────────────────────
def test_per_query_keys(report):
    required = {"precision_at_k", "recall_at_k", "mrr", "retrieved"}
    for qid, data in report["per_query"].items():
        assert set(data.keys()) == required, f"Missing keys for {qid}"


# ── 6. Retrieved list length is exactly K ─────────────────────────────────
def test_retrieved_length_exactly_k(report):
    K = report["K"]
    for qid, data in report["per_query"].items():
        assert len(data["retrieved"]) == K, (
            f"Query {qid}: expected {K} results, got {len(data['retrieved'])}"
        )


# ── 7. Metric values are floats ───────────────────────────────────────────
def test_metric_values_are_floats(report):
    for qid, data in report["per_query"].items():
        assert isinstance(data["precision_at_k"], float), f"{qid} precision not float"
        assert isinstance(data["recall_at_k"], float), f"{qid} recall not float"
        assert isinstance(data["mrr"], float), f"{qid} mrr not float"


# ── 8. Metric values in [0, 1] ────────────────────────────────────────────
def test_metric_values_in_range(report):
    for qid, data in report["per_query"].items():
        assert 0.0 <= data["precision_at_k"] <= 1.0, f"{qid} precision out of range"
        assert 0.0 <= data["recall_at_k"] <= 1.0, f"{qid} recall out of range"
        assert 0.0 <= data["mrr"] <= 1.0, f"{qid} mrr out of range"


# ── 9. Macro avg keys ─────────────────────────────────────────────────────
def test_macro_avg_keys(report):
    assert set(report["macro_avg"].keys()) == {"precision_at_k", "recall_at_k", "mrr"}


# ── 10. Macro avg values in [0, 1] ────────────────────────────────────────
def test_macro_avg_in_range(report):
    for key, val in report["macro_avg"].items():
        assert 0.0 <= val <= 1.0, f"macro_avg.{key} out of range: {val}"


# ── 11. Macro avg is arithmetic mean of per-query values ──────────────────
def test_macro_avg_is_mean(report):
    pq = report["per_query"]
    n = len(pq)
    for metric in ("precision_at_k", "recall_at_k", "mrr"):
        expected = round(sum(v[metric] for v in pq.values()) / n, 6)
        actual = report["macro_avg"][metric]
        assert abs(actual - expected) < 1e-5, (
            f"macro_avg.{metric}: expected {expected}, got {actual}"
        )


# ── 12. Precision formula check ───────────────────────────────────────────
def test_precision_formula(report):
    """Manually verify precision for q1 (relevant: d01, d06)."""
    K = report["K"]
    data = report["per_query"]["q1"]
    relevant = {"d01", "d06"}
    hits = sum(1 for d in data["retrieved"] if d in relevant)
    expected_p = round(hits / K, 6)
    assert abs(data["precision_at_k"] - expected_p) < 1e-6


# ── 13. Recall formula check ──────────────────────────────────────────────
def test_recall_formula(report):
    """Manually verify recall for q1 (relevant: d01, d06)."""
    data = report["per_query"]["q1"]
    relevant = {"d01", "d06"}
    hits = sum(1 for d in data["retrieved"] if d in relevant)
    expected_r = round(hits / len(relevant), 6)
    assert abs(data["recall_at_k"] - expected_r) < 1e-6


# ── 14. MRR formula check ─────────────────────────────────────────────────
def test_mrr_formula(report):
    """Manually verify MRR for q1 (relevant: d01, d06)."""
    data = report["per_query"]["q1"]
    relevant = {"d01", "d06"}
    expected_mrr = 0.0
    for rank, doc_id in enumerate(data["retrieved"], start=1):
        if doc_id in relevant:
            expected_mrr = 1.0 / rank
            break
    expected_mrr = round(expected_mrr, 6)
    assert abs(data["mrr"] - expected_mrr) < 1e-6


# ── 15. q1 retrieves d01 or d06 in top-5 (BM25 sanity) ───────────────────
def test_q1_retrieves_relevant_docs(report):
    """Query 'Python programming language' should retrieve d01 or d06."""
    retrieved = report["per_query"]["q1"]["retrieved"]
    assert "d01" in retrieved or "d06" in retrieved, (
        f"Neither d01 nor d06 in q1 results: {retrieved}"
    )


# ── 16. q3 retrieves at least one of d05, d07, d10, d12 ──────────────────
def test_q3_retrieves_relevant_docs(report):
    """Query about retrieval ranking should surface retrieval-related docs."""
    retrieved = report["per_query"]["q3"]["retrieved"]
    relevant = {"d05", "d07", "d10", "d12"}
    assert any(d in relevant for d in retrieved), (
        f"No relevant doc in q3 results: {retrieved}"
    )


# ── 17. q5 retrieves at least one of d03, d09, d11 ───────────────────────
def test_q5_retrieves_relevant_docs(report):
    """Query about neural network deep learning should surface d03 or d11."""
    retrieved = report["per_query"]["q5"]["retrieved"]
    relevant = {"d03", "d09", "d11"}
    assert any(d in relevant for d in retrieved), (
        f"No relevant doc in q5 results: {retrieved}"
    )


# ── 18. Retrieved doc_ids are strings ─────────────────────────────────────
def test_retrieved_doc_ids_are_strings(report):
    for qid, data in report["per_query"].items():
        for doc_id in data["retrieved"]:
            assert isinstance(doc_id, str), f"{qid}: doc_id {doc_id!r} is not a string"


# ── 19. No duplicate doc_ids in retrieved list ────────────────────────────
def test_no_duplicate_retrieved_docs(report):
    for qid, data in report["per_query"].items():
        retrieved = data["retrieved"]
        assert len(retrieved) == len(set(retrieved)), (
            f"{qid}: duplicate doc_ids in retrieved list: {retrieved}"
        )


# ── 20. Macro avg precision is positive (corpus has relevant docs) ─────────
def test_macro_avg_precision_positive(report):
    assert report["macro_avg"]["precision_at_k"] > 0.0, (
        "Macro-average precision should be > 0 given the corpus and queries"
    )


# ── 21. Macro avg MRR is positive ─────────────────────────────────────────
def test_macro_avg_mrr_positive(report):
    assert report["macro_avg"]["mrr"] > 0.0, (
        "Macro-average MRR should be > 0 given the corpus and queries"
    )


# ── 22. Metric values rounded to 6 decimal places ─────────────────────────
def test_metric_values_rounded(report):
    for qid, data in report["per_query"].items():
        for metric in ("precision_at_k", "recall_at_k", "mrr"):
            val = data[metric]
            assert round(val, 6) == val, (
                f"{qid}.{metric} = {val} is not rounded to 6 decimal places"
            )
    for metric in ("precision_at_k", "recall_at_k", "mrr"):
        val = report["macro_avg"][metric]
        assert round(val, 6) == val


# ── 23. JSON is valid and parseable ───────────────────────────────────────
def test_report_is_valid_json():
    with open("output/report.json") as f:
        content = f.read()
    parsed = json.loads(content)
    assert isinstance(parsed, dict)


# ── 24. q2 precision check ────────────────────────────────────────────────
def test_q2_precision_formula(report):
    """Manually verify precision for q2 (relevant: d02, d06, d08)."""
    K = report["K"]
    data = report["per_query"]["q2"]
    relevant = {"d02", "d06", "d08"}
    hits = sum(1 for d in data["retrieved"] if d in relevant)
    expected_p = round(hits / K, 6)
    assert abs(data["precision_at_k"] - expected_p) < 1e-6
