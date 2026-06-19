from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "output" / "repo" / "qa_eval.py"


def _module():
    spec = importlib.util.spec_from_file_location("qa_eval", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


LABELS = [
    {"id": "q1", "doc_id": "d1", "answers": ["alpha beta"]},
    {"id": "q2", "doc_id": "d2", "answers": ["gamma"]},
    {"id": "q3", "doc_id": "d3", "answers": []},
]
RETRIEVED = {"q1": ["d4", "d1"], "q2": ["d5"], "q3": ["d3"]}
PREDICTIONS = {
    "q1": [{"doc_id": "d1", "answer": "alpha beta"}, {"doc_id": "d4", "answer": "wrong"}],
    "q2": [{"doc_id": "d5", "answer": "gamma"}],
    "q3": [{"doc_id": "d3", "answer": ""}],
}


def test_retriever_recall_and_map_are_rank_aware():
    m = _module()
    metrics = m.evaluate_pipeline(LABELS, RETRIEVED, PREDICTIONS)
    assert metrics["retriever_recall"] == 2 / 3
    assert metrics["retriever_map"] == (1 / 2 + 0 + 1) / 3


def test_reader_exact_match_and_f1_metrics_are_reported():
    m = _module()
    metrics = m.evaluate_pipeline(LABELS, RETRIEVED, PREDICTIONS)
    assert metrics["reader_top1_em"] == 2 / 3
    assert metrics["reader_top1_f1"] == 2 / 3
    assert metrics["reader_topk_em"] == 2 / 3
    assert metrics["reader_topk_f1"] == 2 / 3


def test_unanswerable_questions_are_counted_separately():
    m = _module()
    metrics = m.evaluate_pipeline(LABELS, RETRIEVED, PREDICTIONS)
    assert metrics["reader_top1_no_answer_accuracy"] == 1.0
    assert metrics["answerable_count"] == 2
    assert metrics["no_answer_count"] == 1
