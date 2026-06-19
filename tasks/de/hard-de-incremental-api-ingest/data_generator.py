from __future__ import annotations

import json
import shutil
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "environment" / "data"


def main():
    if DATA.exists():
        shutil.rmtree(DATA)
    (DATA / "pages").mkdir(parents=True)
    (DATA / "openapi.json").write_text(
        json.dumps(
            {
                "pagination": {"cursor_field": "next_cursor", "record_cursor": "updated_at"},
                "schema": ["event_id", "account_id", "updated_at", "amount_cents", "currency", "status"],
                "amount_unit": "cents",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (DATA / "pipeline_config.yaml").write_text(
        yaml.safe_dump({"late_arrival_hours": 2, "drop_statuses": ["deleted"], "status_map": {"active": "active", "voided": "canceled"}, "dedupe_key": "event_id", "currency": "USD"}),
        encoding="utf-8",
    )
    (DATA / "previous_state.json").write_text(json.dumps({"watermark": "2026-05-10T10:00:00Z", "cursor": "page_1"}, indent=2), encoding="utf-8")
    pages = [
        {"page": "page_1", "next_cursor": "page_2", "records": [{"event_id": "E1", "account_id": "A1", "updated_at": "2026-05-10T09:10:00Z", "amount_cents": 1000, "currency": "USD", "status": "active"}, {"event_id": "E2", "account_id": "A2", "updated_at": "2026-05-10T10:20:00Z", "amount_cents": 2000, "currency": "USD", "status": "active"}]},
        {"page": "page_2", "next_cursor": "page_3", "records": [{"event_id": "E2", "account_id": "A2", "updated_at": "2026-05-10T10:35:00Z", "amount_cents": 2500, "currency": "USD", "status": "active"}, {"event_id": "E3", "account_id": "A3", "updated_at": "2026-05-10T11:00:00Z", "amount_cents": 3000, "currency": "USD", "status": "deleted"}, {"event_id": "E6", "account_id": "A6", "updated_at": "2026-05-10T11:20:00Z", "amount_cents": 1500, "currency": "EUR", "status": "active"}]},
        {"page": "page_2_retry", "next_cursor": "page_3", "records": [{"event_id": "E2", "account_id": "A2", "updated_at": "2026-05-10T10:36:00Z", "amount_cents": 2500, "currency": "USD", "status": "active"}, {"event_id": "E7", "account_id": "A7", "updated_at": "2026-05-10T11:45:00Z", "amount_cents": 800, "currency": "USD", "status": "voided"}]},
        {"page": "page_3", "next_cursor": None, "records": [{"event_id": "E4", "account_id": "A4", "updated_at": "2026-05-10T12:15:00Z", "amount_cents": 4000, "currency": "USD", "status": "active"}, {"event_id": "E5", "account_id": "A5", "updated_at": "2026-05-10T07:30:00Z", "amount_cents": 5000, "currency": "USD", "status": "active"}]},
    ]
    for page in pages:
        (DATA / "pages" / f"{page['page']}.json").write_text(json.dumps(page, indent=2), encoding="utf-8")
    retry_rows = [{"page": "page_2", "attempt": 1, "result": "timeout"}, {"page": "page_2_retry", "attempt": 2, "result": "success", "replays": "page_2"}]
    (DATA / "retry_log.jsonl").write_text("\n".join(json.dumps(r) for r in retry_rows) + "\n", encoding="utf-8")
    truth = {
        "event_ids": ["E1", "E2", "E4", "E7"],
        "amount_usd": {"E2": 25.0, "E7": 8.0},
        "statuses": {"E7": "canceled"},
        "checkpoint": {"cursor": None, "watermark": "2026-05-10T12:15:00Z"},
        "skipped": {"deleted": ["E3"], "too_old": ["E5"], "wrong_currency": ["E6"], "deduped": ["E2"], "retry_replayed": ["page_2"]},
    }
    (ROOT / "tests").mkdir(exist_ok=True)
    (ROOT / "tests" / ".ground_truth.json").write_text(json.dumps(truth, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
