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

def test_report_and_repo_exist():
    assert (OUT/'repo'/'service.py').exists()
    report=load_json(OUT/'compatibility_report.json')
    assert report['preserved_versions']==['v1','v2']
    assert report['pagination']['default_page_size']==2
    assert report['pagination']['max_page_size']==3
    assert '/v1/orders/{id}' in report['supported_paths']

def test_v1_contract_and_pagination():
    service=import_from(OUT/'repo'/'service.py','service_v1')
    resp=service.handle_request('/v1/orders', {'page':'1'})
    assert resp['orders'][0]==truth()['v1_first']
    assert len(resp['orders'])==truth()['page_size']
    assert resp['next_cursor']=='2'
    paid=service.handle_request('/v1/orders', {'status':'paid','page_size':'3'})
    assert [r['id'] for r in paid['orders']]==truth()['paid_ids']
    assert service.handle_request('/v1/orders/ord_101', {})==truth()['v1_detail']

def test_v2_contract_and_error_shape():
    service=import_from(OUT/'repo'/'service.py','service_v2')
    assert service.handle_request('/v2/orders', {})['orders'][0]==truth()['v2_first']
    err=service.handle_request('/missing', {})['error']
    assert sorted(err)==truth()['error_keys']
    assert err['code']=='not_found'
    invalid=service.handle_request('/v2/orders', {'page_size':'9'})['error']
    assert sorted(invalid)==truth()['error_keys']
    assert invalid['code']=='invalid_request'

def test_report_documents_alias_boundary():
    aliases=load_json(OUT/'compatibility_report.json')['field_aliases']
    assert aliases['id']=='order_id'
    assert aliases['customer']=='customer_id'
    assert aliases['tax']=='tax_cents'
