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

def migrated_connection(tmp_path):
    db=tmp_path/'legacy.db'; shutil.copy(DATA/'legacy.db', db)
    con=sqlite3.connect(db); con.executescript((OUT/'migration.sql').read_text(encoding='utf-8')); return con

def test_migration_creates_contract_and_preserves_counts(tmp_path):
    con=migrated_connection(tmp_path); exp=truth()
    assert con.execute('select count(*) from dim_customer').fetchone()[0]==exp['dim_customer_count']
    assert con.execute('select count(*) from fact_order').fetchone()[0]==exp['fact_order_count']
    assert con.execute('select email from dim_customer where customer_id="C2"').fetchone()[0]==exp['fallback_email']
    countries=dict(con.execute('select customer_id, country from dim_customer').fetchall())
    assert countries==exp['normalized_countries']

def test_downstream_queries_match_expected_results(tmp_path):
    con=migrated_connection(tmp_path); exp=truth()
    rows=dict(con.execute('select country, round(sum(net_amount_usd),2) from fact_order join dim_customer using(customer_id) where status="paid" group by country').fetchall())
    assert rows==exp['paid_revenue']
    assert con.execute('select count(*) from fact_order where shipped_at is not null').fetchone()[0]==exp['shipped_count']
    carriers=dict(con.execute('select order_id, carrier from fact_order where carrier is not null').fetchall())
    assert carriers==exp['latest_carriers']

def test_amounts_and_statuses_are_backfilled_from_multiple_sources(tmp_path):
    con=migrated_connection(tmp_path); exp=truth()
    amounts=dict(con.execute('select order_id, round(net_amount_usd,2) from fact_order').fetchall())
    assert amounts==exp['net_amounts']
    statuses=dict(con.execute('select order_id, status from fact_order where order_id in ("O2","O3")').fetchall())
    assert statuses==exp['statuses']

def test_rollback_removes_v2_tables_without_touching_legacy(tmp_path):
    con=migrated_connection(tmp_path); con.executescript((OUT/'rollback.sql').read_text(encoding='utf-8'))
    tables={r[0] for r in con.execute("select name from sqlite_master where type='table'")}
    assert {'customers','orders','shipments'}.issubset(tables)
    assert 'fact_order' not in tables and 'dim_customer' not in tables

def test_validation_report_documents_backfill_and_rollback():
    report=load_json(OUT/'validation_report.json')
    assert report['rollback_safe'] is True
    assert 'unknown@example.invalid' in report['nullability_fix']
    assert 'order_items' in report['amount_backfill']
    assert 'latest' in report['shipment_deduplication']
