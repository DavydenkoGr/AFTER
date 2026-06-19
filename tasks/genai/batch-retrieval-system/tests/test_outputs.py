import json
import os

import pytest

RESULTS_FILE = "output/results.json"


@pytest.fixture(scope="module")
def results():
    with open(RESULTS_FILE) as f:
        return json.load(f)

# ── Basic structure ──────────────────────────────────────────────────────────

def test_results_file_exists():
    assert os.path.exists(RESULTS_FILE)

def test_results_is_valid_json(results):
    assert isinstance(results, dict)

def test_top_level_keys(results):
    assert "broadcast" in results
    assert "per_query" in results
    assert "error_message" in results

def test_broadcast_is_list(results):
    assert isinstance(results["broadcast"], list)

def test_per_query_is_list(results):
    assert isinstance(results["per_query"], list)

def test_broadcast_has_six_query_results(results):
    assert len(results["broadcast"]) == 6

def test_per_query_has_six_query_results(results):
    assert len(results["per_query"]) == 6

# ── Broadcast filter: only science docs ─────────────────────────────────────

SCIENCE_IDS = {"d01", "d04", "d07", "d10"}
HISTORY_IDS = {"d03", "d06", "d09", "d12"}
TECH_IDS    = {"d02", "d05", "d08", "d11"}

def test_broadcast_only_science_docs(results):
    for query_result in results["broadcast"]:
        returned_ids = {pair[0] for pair in query_result}
        assert returned_ids.issubset(SCIENCE_IDS), (
            f"Non-science doc in broadcast result: {returned_ids - SCIENCE_IDS}"
        )

def test_broadcast_scores_are_floats(results):
    for query_result in results["broadcast"]:
        for doc_id, score in query_result:
            assert isinstance(score, (int, float))

def test_broadcast_descending_score_order(results):
    for query_result in results["broadcast"]:
        scores = [pair[1] for pair in query_result]
        assert scores == sorted(scores, reverse=True), "Scores not in descending order"

def test_broadcast_query0_top_result_is_science(results):
    # Query 0 is about quantum physics science — should return science docs only
    q0 = results["broadcast"][0]
    assert len(q0) > 0
    assert q0[0][0] in SCIENCE_IDS

# ── Per-query filter correctness ─────────────────────────────────────────────

def test_per_query_q0_science_only(results):
    returned_ids = {pair[0] for pair in results["per_query"][0]}
    assert returned_ids.issubset(SCIENCE_IDS)

def test_per_query_q1_history_only(results):
    returned_ids = {pair[0] for pair in results["per_query"][1]}
    assert returned_ids.issubset(HISTORY_IDS)

def test_per_query_q2_tech_only(results):
    returned_ids = {pair[0] for pair in results["per_query"][2]}
    assert returned_ids.issubset(TECH_IDS)

def test_per_query_q3_science_2023_only(results):
    # filter: category=science, year=2023 -> only d10
    returned_ids = {pair[0] for pair in results["per_query"][3]}
    assert returned_ids.issubset({"d10"})

def test_per_query_q4_tech_2020_only(results):
    # filter: category=tech, year=2020 -> only d05
    returned_ids = {pair[0] for pair in results["per_query"][4]}
    assert returned_ids.issubset({"d05"})

def test_per_query_q5_history_2022_only(results):
    # filter: category=history, year=2022 -> only d09
    returned_ids = {pair[0] for pair in results["per_query"][5]}
    assert returned_ids.issubset({"d09"})

def test_per_query_descending_score_order(results):
    for query_result in results["per_query"]:
        scores = [pair[1] for pair in query_result]
        assert scores == sorted(scores, reverse=True)

# ── Error message ────────────────────────────────────────────────────────────

def test_error_message_not_empty(results):
    assert len(results["error_message"]) > 0

def test_error_message_contains_filter_length(results):
    # The bad filter list had length 2
    assert "2" in results["error_message"]

def test_error_message_contains_query_length(results):
    # There were 6 queries
    assert "6" in results["error_message"]

def test_error_message_contains_both_lengths(results):
    msg = results["error_message"]
    assert "2" in msg and "6" in msg

# ── Tie-breaking: ascending doc_id when scores equal ─────────────────────────

def test_tie_breaking_ascending_doc_id(results):
    """Within any group of equal scores, doc_ids must be ascending."""
    for section in ("broadcast", "per_query"):
        for query_result in results[section]:
            i = 0
            while i < len(query_result):
                j = i
                while j < len(query_result) and query_result[j][1] == query_result[i][1]:
                    j += 1
                tied_ids = [query_result[k][0] for k in range(i, j)]
                assert tied_ids == sorted(tied_ids), (
                    f"Tie-breaking violated in {section}: {tied_ids}"
                )
                i = j
