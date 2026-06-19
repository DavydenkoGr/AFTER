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

def ids(rows): return [r['id'] for r in rows]

def test_public_api_outputs_match_policy_for_each_user():
    plugin=import_from(OUT/'repo'/'plugins.py','plugins')
    db=str(DATA/'sample_workspace.sqlite')
    for user, exp in truth().items():
        assert ids(plugin.visible_tasks(db,user))==exp['tasks']
        assert ids(plugin.visible_documents(db,user))==exp['documents']
        assert ids(plugin.audit_events(db,user))==exp['events']

def test_serialized_shapes_are_stable():
    plugin=import_from(OUT/'repo'/'plugins.py','plugins_shape')
    db=str(DATA/'sample_workspace.sqlite')
    assert set(plugin.visible_tasks(db,'u_viewer')[0])=={'id','title','visibility'}
    assert set(plugin.visible_documents(db,'u_viewer')[0])=={'id','title','visibility'}
    assert set(plugin.audit_events(db,'u_viewer')[0])=={'id','event_type','visibility'}

def test_migration_note_documents_contract_and_policy():
    note=load_json(OUT/'plugin_migration_note.json')
    assert note['preserved_apis']==['visible_tasks','visible_documents','audit_events']
    assert any('confidential' in item for item in note['policy_changes'])
    assert any('archived' in item for item in note['policy_changes'])
    assert any('suspended' in item for item in note['policy_changes'])
    assert any('stable serialized fields' in item for item in note['query_invariants'])

def test_confidential_rows_do_not_leak_to_non_admin_member():
    plugin=import_from(OUT/'repo'/'plugins.py','plugins_no_leak')
    db=str(DATA/'sample_workspace.sqlite')
    assert 'D3' not in ids(plugin.visible_documents(db,'u_viewer'))
    assert 'A3' not in ids(plugin.audit_events(db,'u_viewer'))

def test_archived_and_suspended_membership_edges():
    plugin=import_from(OUT/'repo'/'plugins.py','plugins_archived')
    db=str(DATA/'sample_workspace.sqlite')
    assert 'T5' not in ids(plugin.visible_tasks(db,'u_viewer'))
    assert 'T5' in ids(plugin.visible_tasks(db,'u_admin'))
    assert ids(plugin.visible_tasks(db,'u_suspended'))==truth()['u_suspended']['tasks']
