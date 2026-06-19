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

def test_claim_verdicts_and_citations_match_expected():
    audit=load_json(OUT/'claim_audit.json')['claims']; by_id={c['claim_id']:c for c in audit}; exp=truth()
    assert {k:v['verdict'] for k,v in by_id.items()}==exp['verdicts']
    for claim_id, cites in exp['citations'].items():
        assert by_id[claim_id]['citations']==cites
        assert by_id[claim_id]['citation_pages']
        assert by_id[claim_id]['evidence_excerpt']

def test_leaderboard_order_and_scores_follow_rubric():
    rows=read_csv(OUT/'leaderboard.csv'); exp=truth()
    assert [r['method'] for r in rows]==exp['leaderboard']
    for row in rows:
        assert math.isclose(float(row['score']), exp['scores'][row['method']], abs_tol=0.001)

def test_outputs_have_complete_claim_and_rank_sets():
    assert len(load_json(OUT/'claim_audit.json')['claims'])==truth()['claim_count']
    rows=read_csv(OUT/'leaderboard.csv')
    assert [int(r['rank']) for r in rows]==[1,2,3]

def test_contradicted_public_split_claim_uses_gamma_evidence():
    by_id={c['claim_id']:c for c in load_json(OUT/'claim_audit.json')['claims']}
    assert by_id['C4']['verdict']=='contradicted'
    assert 'private validation split' in by_id['C4']['evidence_excerpt']
    assert by_id['C4']['reported_split']==truth()['splits']['C4']
