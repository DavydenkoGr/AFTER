from __future__ import annotations
import csv, json, math
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "environment" / "data"
OUT = ROOT / "output"

def load_json(path: Path): return json.loads(path.read_text(encoding="utf-8"))
def truth(): return load_json(ROOT / "tests" / ".ground_truth.json")
def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8") as f: return list(csv.DictReader(f))

from openpyxl import load_workbook

def test_audit_json_flags_exclusions_and_srm():
    audit=load_json(OUT/'experiment_audit.json'); exp=truth()
    assert audit['excluded_users']==exp['excluded_users']
    assert audit['assignment_conflicts']==exp['assignment_conflicts']
    assert audit['srm_flag'] is exp['srm_flag']
    assert math.isclose(audit['treatment_share'], exp['treatment_share'], abs_tol=0.001)

def test_segment_and_adjusted_lifts_match_expected():
    audit=load_json(OUT/'experiment_audit.json'); exp=truth()
    for seg, lift in exp['segment_lift'].items():
        assert math.isclose(audit['segment_lift'][seg], lift, abs_tol=0.08)
    assert math.isclose(audit['stratified_lift'], exp['stratified_lift'], abs_tol=0.08)
    assert math.isclose(audit['cuped_adjusted_lift'], exp['cuped_adjusted_lift'], abs_tol=0.08)

def test_workbook_contains_summary_and_segments():
    wb=load_workbook(OUT/'experiment_audit.xlsx', data_only=True)
    assert {'Summary','Segments','Exclusions'}.issubset(wb.sheetnames)
    summary={r[0]:r[1] for r in wb['Summary'].iter_rows(min_row=2, values_only=True)}
    assert 'srm_flag' in summary and 'cuped_adjusted_lift' in summary
    assert wb['Segments'].max_row >= 3

def test_bot_users_do_not_appear_in_clean_estimates():
    audit=load_json(OUT/'experiment_audit.json')
    assert set(audit['excluded_users'])==set(truth()['excluded_users'])
    assert set(audit['assignment_conflicts'])==set(truth()['assignment_conflicts'])
