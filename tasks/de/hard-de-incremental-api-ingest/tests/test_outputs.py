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

import pandas as pd

def test_events_parquet_schema_and_rows():
    exp=truth(); df=pd.read_parquet(OUT/'events.parquet')
    assert list(df['event_id'])==exp['event_ids']
    assert {'event_id','account_id','updated_at','amount_cents','amount_usd','currency','status','source_page'}.issubset(df.columns)
    assert dict(zip(df['event_id'], df['amount_usd']))['E2']==exp['amount_usd']['E2']
    assert dict(zip(df['event_id'], df['status']))['E7']==exp['statuses']['E7']

def test_checkpoint_matches_final_page_and_watermark():
    assert load_json(OUT/'checkpoint.json')==truth()['checkpoint']

def test_ingest_report_explains_skips_and_replays():
    report=load_json(OUT/'ingest_report.json')
    assert report['included_event_ids']==truth()['event_ids']
    assert report['skipped']==truth()['skipped']
    assert report['late_arrival_hours']==2
    assert report['retry_log_entries']==2

def test_deleted_and_too_old_records_are_absent():
    df=pd.read_parquet(OUT/'events.parquet')
    absent=set(truth()['skipped']['deleted']+truth()['skipped']['too_old']+truth()['skipped']['wrong_currency'])
    assert absent.isdisjoint(set(df['event_id']))
    assert 'page_2' not in set(df['source_page'])
