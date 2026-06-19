from __future__ import annotations
import csv, json, math, shutil, sqlite3
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "environment" / "data"
OUT = ROOT / "output"

def load_json(path: Path): return json.loads(path.read_text(encoding="utf-8"))
def truth(): return load_json(ROOT / "tests" / ".ground_truth.json")
def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8") as f: return list(csv.DictReader(f))

def test_canonical_feed_matches_cleaned_expected_rows():
    rows=read_csv(OUT/'canonical_feed.csv'); exp=truth()['canonical_rows']
    assert len(rows)==len(exp)
    for row, expected in zip(rows, exp):
        assert row['partner_id']==expected['partner_id'] and row['sku']==expected['sku']
        assert math.isclose(float(row['quantity_kg']), expected['quantity_kg'], abs_tol=1e-5)
        assert row['category']==expected['category']
        assert row['lot_id']==expected['lot_id']

def test_quality_report_lists_seeded_bad_records():
    report=load_json(OUT/'quality_report.json')
    assert report['accepted_count']==5
    assert report['rejected']==truth()['rejected']
    assert report['override_applied']==truth()['override_applied']

def test_quality_rules_capture_units_categories_and_bounds():
    rules=load_json(OUT/'quality_rules.json')
    assert rules['dedupe_key']==['partner_id','sku']
    assert math.isclose(rules['unit_conversions']['lb'],0.453592,abs_tol=1e-9)
    assert math.isclose(rules['unit_conversions']['oz'],0.0283495,abs_tol=1e-9)
    assert rules['positive_quantity'] is True
    assert set(rules['valid_categories'])=={'beverage','produce','snack'}
    assert 'P8:SKU-8' in rules['partner_overrides']

def test_bad_records_absent_from_canonical_feed():
    keys={f"{r['partner_id']}:{r['sku']}" for r in read_csv(OUT/'canonical_feed.csv')}
    assert {'P3:SKU-3','P4:SKU-4','P7:SKU-7'}.isdisjoint(keys)
