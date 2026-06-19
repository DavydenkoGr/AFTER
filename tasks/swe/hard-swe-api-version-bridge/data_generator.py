from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "environment" / "data"

service_lines = [
    "ORDERS = [",
    "    {'id': 'ord_100', 'total_cents': 1200, 'tax_cents': 96, 'state': 'paid', 'customer_id': 'cus_a', 'created_at': '2026-01-02'},",
    "    {'id': 'ord_101', 'total_cents': 3400, 'tax_cents': 272, 'state': 'shipped', 'customer_id': 'cus_b', 'created_at': '2026-01-03'},",
    "    {'id': 'ord_102', 'total_cents': 9900, 'tax_cents': 792, 'state': 'paid', 'customer_id': 'cus_c', 'created_at': '2026-01-04'},",
    "    {'id': 'ord_103', 'total_cents': 500, 'tax_cents': 40, 'state': 'canceled', 'customer_id': 'cus_a', 'created_at': '2026-01-05'},",
    "]",
    "def handle_request(path, params=None):",
    "    params = params or {}",
    "    if path == '/v1/orders':",
    "        return {'orders': ORDERS, 'next_cursor': None}",
    "    if path == '/v2/orders':",
    "        return {'orders': [{'id': o['id'], 'total': o['total_cents'], 'status': o['state']} for o in ORDERS]}",
    "    return {'error': 'not found'}",
]


def main():
    if DATA.exists():
        shutil.rmtree(DATA)
    (DATA / "repo").mkdir(parents=True)
    (DATA / "client_examples").mkdir()
    (DATA / "repo" / "service.py").write_text("\n".join(service_lines) + "\n", encoding="utf-8")
    (DATA / "openapi_v1.json").write_text(
        json.dumps(
            {
                "paths": {
                    "/v1/orders": {
                        "query": {"status": ["paid", "shipped", "canceled"], "page_size_default": 2, "page_size_max": 3},
                        "response_fields": ["id", "total", "tax", "status", "customer", "created_at"],
                        "error": {"code": "string", "message": "string", "request_id": "string"},
                    },
                    "/v1/orders/{id}": {"response_fields": ["id", "total", "tax", "status", "customer", "created_at"]},
                }
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (DATA / "v2_migration_note.md").write_text(
        "\n".join(
            [
                "# v2 Migration Note",
                "",
                "## Paths",
                "v2 uses `/v2/orders` and `/v2/orders/{order_id}`. v1 keeps `/v1/orders` and",
                "`/v1/orders/{id}`. Both versions must be served from the same handler.",
                "",
                "## Field shapes",
                "v2 list/detail responses expose `order_id, total_cents, tax_cents, state,",
                "customer_id, created_at`. v1 must preserve the legacy aliases:",
                "`id` <- `order_id`, `total` <- `total_cents`, `tax` <- `tax_cents`,",
                "`status` <- `state`, `customer` <- `customer_id`. v1 monetary fields",
                "(`total`, `tax`) are reported as **dollars (float)**, computed as the",
                "v2 cents value divided by 100. v2 amounts stay in cents (int).",
                "",
                "## Filtering",
                "Both versions accept either `status=` or `state=` as the filter query",
                "parameter and match against the row's state.",
                "",
                "## Pagination",
                "List endpoints accept `page` (1-based) and `page_size` query parameters.",
                "Default `page_size` is 2; maximum allowed `page_size` is 3.",
                "Responses include `next_cursor`: the decimal-string representation of",
                "the **next page number** when more rows remain, otherwise `null`.",
                "(So if the client just received page N and more rows exist, `next_cursor`",
                "equals `str(N + 1)`.)",
                "",
                "## Error shape",
                "Errors are returned as `{'error': {'code': ..., 'message': ..., 'request_id': ...}}`.",
                "Allowed `code` vocabulary:",
                "- `not_found` -- unknown path, or detail lookup with no matching order_id.",
                "- `invalid_request` -- non-integer or out-of-range `page` / `page_size`.",
                "`request_id` is a fixed local-fixture string for this offline service.",
                "",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (DATA / "client_examples" / "v1_client.py").write_text(
        'FIELDS = ["id", "total", "tax", "status", "customer", "created_at"]\nSTATUS_FILTER = "paid"\n',
        encoding="utf-8",
    )
    (DATA / "client_examples" / "v2_client.py").write_text(
        'FIELDS = ["order_id", "total_cents", "tax_cents", "state", "customer_id", "created_at"]\nSTATE_FILTER = "paid"\n',
        encoding="utf-8",
    )
    truth = {
        "v1_first": {"id": "ord_100", "total": 12.0, "tax": 0.96, "status": "paid", "customer": "cus_a", "created_at": "2026-01-02"},
        "v2_first": {"order_id": "ord_100", "total_cents": 1200, "tax_cents": 96, "state": "paid", "customer_id": "cus_a", "created_at": "2026-01-02"},
        "v1_detail": {"id": "ord_101", "total": 34.0, "tax": 2.72, "status": "shipped", "customer": "cus_b", "created_at": "2026-01-03"},
        "paid_ids": ["ord_100", "ord_102"],
        "page_size": 2,
        "error_keys": ["code", "message", "request_id"],
    }
    (ROOT / "tests").mkdir(exist_ok=True)
    (ROOT / "tests" / ".ground_truth.json").write_text(json.dumps(truth, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
