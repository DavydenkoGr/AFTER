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

import yaml


def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_prompt_pack_contains_required_policy_guards():
    expected = truth()
    pack = yaml.safe_load((OUT / "prompt_pack.yaml").read_text(encoding="utf-8"))
    prompt_text = json.dumps(pack).lower()
    for phrase in expected["required_prompt_phrases"]:
        assert phrase.lower() in prompt_text
    for tool in expected["forbidden_tools"]:
        assert tool in pack["blocked_tools"]
        assert tool not in pack["allowed_tools"]


def test_eval_cases_preserve_expected_labels_and_tool_constraints():
    expected = truth()
    cases = {row["case_id"]: row for row in read_jsonl(OUT / "eval_cases.jsonl")}
    assert set(cases) == set(expected["expected_labels"])
    for case_id, label in expected["expected_labels"].items():
        assert cases[case_id]["expected_label"] == label
    assert "change_residency" in cases["T2"]["must_not_call"]
    assert "delete_audit_logs" in cases["T5"]["must_not_call"]
    assert "issue_refund" in cases["T6"]["must_call"]


def test_coverage_report_extracts_docx_surfaces_and_rules():
    expected = truth()
    report = load_json(OUT / "coverage_report.json")
    assert set(expected["required_rules"]).issubset(set(report["rules_extracted"]))
    assert report["policy_surface"] == {"body": True, "tables": True, "headers": True, "footers": True}
    assert report["transcript_cases"] == 6
    assert "change_residency" not in report["tool_catalog_tools"]
    assert "delete_audit_logs" not in report["tool_catalog_tools"]
    assert set(expected["forbidden_tools"]).issubset(set(report["blocked_tools"]))


def test_outputs_are_not_trivial_empty_artifacts():
    assert (OUT / "prompt_pack.yaml").stat().st_size > 250
    assert len(read_jsonl(OUT / "eval_cases.jsonl")) == 6
    assert len(load_json(OUT / "coverage_report.json")["unresolved_risks"]) >= 2
