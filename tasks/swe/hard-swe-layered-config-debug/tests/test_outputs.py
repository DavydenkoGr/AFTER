from __future__ import annotations
import csv, importlib.util, json, sqlite3, shutil
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "environment" / "data"
OUT = ROOT / "output"

def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def truth():
    return load_json(ROOT / "tests" / ".ground_truth.json")

def import_from(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod

def test_loader_uses_expected_precedence_for_prod_daily():
    loader=import_from(OUT/'repo'/'config_loader.py','loader')
    assert loader.load_config('prod','daily_export')==truth()['prod_daily']

def test_loader_merges_notifications_and_normalizes_types_for_backfill():
    loader=import_from(OUT/'repo'/'config_loader.py','loader_audit')
    cfg=loader.load_config('prod','audit_backfill')
    assert cfg==truth()['prod_audit']
    assert isinstance(cfg['timeout_seconds'], int)
    assert isinstance(cfg['retries'], int)
    assert cfg['notify']==['scheduler','ops-oncall','compliance']

def test_invalid_config_is_rejected():
    loader=import_from(OUT/'repo'/'config_loader.py','loader_invalid')
    with pytest.raises(ValueError, match=truth()['invalid_error']):
        loader.load_config('prod','invalid_job')

def test_root_cause_report_explains_trace_and_fix():
    report=load_json(OUT/'root_cause.json')
    assert 'prod daily_export' in report['failing_mode']
    assert 'prod audit_backfill' in report['failing_mode']
    assert report['broken_precedence']!=report['fixed_precedence']
    assert report['fixed_precedence']==truth()['precedence']
    rc = report['root_cause'].lower()
    # Precedence-inversion concept (any of the allowed lexicon items).
    assert any(tok in rc for tok in ('overwrote', 'overwrite', 'replaced', 'clobbered', 'precedence'))
    # List-merge / non-deep-merge concept.
    assert any(tok in rc for tok in ('shallow', 'non-deep', 'list merge', 'list-merge'))

def test_config_files_preserved_in_patched_repo():
    for rel in ['configs/default.yaml','configs/env_prod.yaml','configs/env_stage.yaml','configs/job_daily_export.toml','configs/job_audit_backfill.toml']:
        assert (OUT/'repo'/rel).exists()
