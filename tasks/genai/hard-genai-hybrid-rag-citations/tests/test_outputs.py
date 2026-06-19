from __future__ import annotations

import csv
import importlib.util
import json
import math
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "environment" / "data"
OUT = ROOT / "output"
TRUTH = ROOT / "tests" / ".ground_truth.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def truth():
    return load_json(TRUTH)


def import_from(path: Path, name: str = "candidate"):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_rankings_and_answers_exist_with_expected_query_set():
    for rel in ["rankings.jsonl", "answers.jsonl", "rag_eval_report.json"]:
        assert (OUT / rel).exists(), f"missing {rel}"
    rankings = read_jsonl(OUT / "rankings.jsonl")
    answers = read_jsonl(OUT / "answers.jsonl")
    assert {r["query_id"] for r in rankings} == {"Q1", "Q2", "Q3", "Q4"}
    assert {a["query_id"] for a in answers} == {"Q1", "Q2", "Q3", "Q4"}


def test_top_ranked_docs_match_relevance_judgments():
    expected = truth()
    rankings = {r["query_id"]: r["doc_ids"] for r in read_jsonl(OUT / "rankings.jsonl")}
    for qid, docs in expected["top_docs"].items():
        # The top-1 must be the single best current-policy doc; every required
        # relevant doc listed in `top_docs[qid]` must appear in top-3, but the
        # ordering of secondary slots is not load-bearing. When a query has
        # only one strongly relevant doc (e.g. Q3), `top_docs` lists only that
        # one and the remaining top-3 slots are unconstrained except by the
        # near-miss rule below.
        assert rankings[qid][0] == docs[0]
        assert set(docs).issubset(set(rankings[qid][:3]))
    for qid, near_miss in expected["legacy_or_near_miss"].items():
        # Named legacy / near-miss docs (per retrieval_guidelines.md) must not
        # appear anywhere in the top-3, not just at top-1.
        assert near_miss not in rankings[qid][:3]


def test_answers_are_grounded_in_required_citations():
    expected = truth()
    answers = {a["query_id"]: a for a in read_jsonl(OUT / "answers.jsonl")}
    for qid, citations in expected["required_citations"].items():
        assert set(citations).issubset(set(answers[qid]["citations"]))
        lower = answers[qid]["answer"].lower()
        for snippet in expected["answer_snippets"][qid]:
            assert snippet.lower() in lower


def test_report_metrics_are_high_and_consistent():
    expected = truth()
    report = load_json(OUT / "rag_eval_report.json")
    assert report["recall_at_3"] >= expected["min_recall_at_3"]
    assert report["ndcg_at_3"] >= expected["min_ndcg_at_3"]
    for qid, summary in report["grounding"].items():
        assert summary["unsupported_claims"] == 0
        assert summary["cited_docs"]
    # baseline_failures_found must be a non-empty list of identifiers; the
    # solver must surface at least one failure-mode that mentions the legacy
    # refund mis-ranking (case-insensitive substring "legacy" + "refund").
    failures = report["baseline_failures_found"]
    assert isinstance(failures, list) and failures
    assert any(
        "legacy" in str(item).lower() and "refund" in str(item).lower()
        for item in failures
    ), failures
