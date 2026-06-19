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

from docx import Document
from openpyxl import load_workbook


def test_required_files_exist_and_are_readable():
    for rel in ["decision_trace.json", "vendor_scorecard.xlsx", "recommendation_memo.docx"]:
        path = OUT / rel
        assert path.exists(), f"missing {rel}"
        assert path.stat().st_size > 100, f"{rel} is unexpectedly small"


def test_decision_trace_matches_rubric_result():
    expected = truth()
    trace = load_json(OUT / "decision_trace.json")
    assert trace["recommended_vendor"] == expected["recommended_vendor"]
    assert trace["ranked_vendors"] == expected["ranked_vendors"]
    assert trace["disqualified_vendors"] == expected["disqualified_vendors"]
    for vendor, score in expected["total_scores"].items():
        assert math.isclose(float(trace["total_scores"][vendor]), score, abs_tol=0.15)
    for vendor, cost in expected["adjusted_costs"].items():
        assert math.isclose(float(trace["adjusted_costs"][vendor]), cost, abs_tol=0.5)
    assert len(trace["clarifications_used"]) == 3


def test_component_scores_and_evidence_are_consistent():
    expected = truth()
    trace = load_json(OUT / "decision_trace.json")
    for vendor, components in expected["component_scores"].items():
        for key, value in components.items():
            assert math.isclose(float(trace["component_scores"][vendor][key]), value, abs_tol=0.2)
    joined = "\n".join("\n".join(v) for v in trace["evidence"].values())
    for snippets in expected["required_evidence"].values():
        for snippet in snippets:
            assert snippet.lower() in joined.lower()


def test_scorecard_workbook_has_ranked_scores():
    wb = load_workbook(OUT / "vendor_scorecard.xlsx", data_only=False)
    assert "Scores" in wb.sheetnames
    rows = list(wb["Scores"].iter_rows(values_only=True))
    assert rows[0] == ("Vendor", "Technical", "Delivery", "Price", "Risk", "Total", "Rank")
    vendors = [row[0] for row in rows[1:]]
    assert vendors == truth()["ranked_vendors"]
    assert [row[6] for row in rows[1:]] == [1, 2, 3]


def test_recommendation_memo_names_decision_and_exception():
    expected = truth()
    text = "\n".join(p.text for p in Document(OUT / "recommendation_memo.docx").paragraphs)
    # The rubric documents the template "Recommended vendor: <name>".
    winner = expected["recommended_vendor"]
    assert f"Recommended vendor: {winner}" in text, (
        "Memo must contain the template phrase 'Recommended vendor: <name>'"
    )
    # The memo must reference at least one other vendor by name.
    other_vendors = [v for v in expected["ranked_vendors"] if v != winner]
    assert any(v in text for v in other_vendors), (
        "Memo must reference at least one other vendor by name"
    )
    assert "data residency" in text.lower()
