from __future__ import annotations

import json
import shutil
from pathlib import Path

DATA = Path("../environment/data")

patched_lines = [
    "ORDERS = [",
    "    {'id': 'ord_100', 'total_cents': 1200, 'tax_cents': 96, 'state': 'paid', 'customer_id': 'cus_a', 'created_at': '2026-01-02'},",
    "    {'id': 'ord_101', 'total_cents': 3400, 'tax_cents': 272, 'state': 'shipped', 'customer_id': 'cus_b', 'created_at': '2026-01-03'},",
    "    {'id': 'ord_102', 'total_cents': 9900, 'tax_cents': 792, 'state': 'paid', 'customer_id': 'cus_c', 'created_at': '2026-01-04'},",
    "    {'id': 'ord_103', 'total_cents': 500, 'tax_cents': 40, 'state': 'canceled', 'customer_id': 'cus_a', 'created_at': '2026-01-05'},",
    "]",
    "def _error(code, message): return {'error': {'code': code, 'message': message, 'request_id': 'local-fixture'}}",
    "def _filtered(params):",
    "    status = params.get('status') or params.get('state')",
    "    return [o for o in ORDERS if not status or o['state'] == status]",
    "def _page(rows, params):",
    "    try: page = int(params.get('page', params.get('cursor', 1))); page_size = int(params.get('page_size', 2))",
    "    except ValueError: return None, None, _error('invalid_request', 'page and page_size must be integers')",
    "    if page_size < 1 or page_size > 3: return None, None, _error('invalid_request', 'page_size must be between 1 and 3')",
    "    start = (page - 1) * page_size; end = start + page_size",
    "    return rows[start:end], (str(page + 1) if end < len(rows) else None), None",
    "def _v1(o): return {'id': o['id'], 'total': o['total_cents']/100, 'tax': o['tax_cents']/100, 'status': o['state'], 'customer': o['customer_id'], 'created_at': o['created_at']}",
    "def _v2(o): return {'order_id': o['id'], 'total_cents': o['total_cents'], 'tax_cents': o['tax_cents'], 'state': o['state'], 'customer_id': o['customer_id'], 'created_at': o['created_at']}",
    "def _by_id(order_id): return next((o for o in ORDERS if o['id'] == order_id), None)",
    "def handle_request(path, params=None):",
    "    params = params or {}",
    "    if path.startswith('/v1/orders/') and path.count('/') == 3:",
    "        row = _by_id(path.rsplit('/', 1)[1]); return _v1(row) if row else _error('not_found', 'order not found')",
    "    if path.startswith('/v2/orders/') and path.count('/') == 3:",
    "        row = _by_id(path.rsplit('/', 1)[1]); return _v2(row) if row else _error('not_found', 'order not found')",
    "    if path in ('/v1/orders', '/v2/orders'):",
    "        rows, next_cursor, err = _page(_filtered(params), params)",
    "        if err: return err",
    "        conv = _v1 if path.startswith('/v1/') else _v2",
    "        return {'orders': [conv(o) for o in rows], 'next_cursor': next_cursor}",
    "    return _error('not_found', f'Unknown path: {path}')",
]


def main():
    shutil.copytree(DATA / "repo", "repo", dirs_exist_ok=True)
    Path("repo/service.py").write_text("\n".join(patched_lines) + "\n", encoding="utf-8")
    report = {
        "preserved_versions": ["v1", "v2"],
        "field_aliases": {"id": "order_id", "total": "total_cents", "tax": "tax_cents", "status": "state", "customer": "customer_id"},
        "supported_paths": ["/v1/orders", "/v1/orders/{id}", "/v2/orders", "/v2/orders/{order_id}"],
        "filters": ["status", "state"],
        "pagination": {"default_page_size": 2, "max_page_size": 3, "cursor_field": "next_cursor"},
        "error_shape": {"code": "not_found", "message": "Unknown path", "request_id": "local-fixture"},
    }
    Path("compatibility_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
