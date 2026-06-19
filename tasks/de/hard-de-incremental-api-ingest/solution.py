from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import yaml

DATA = Path("../environment/data")


def parse(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main():
    # OpenAPI fixture defines the visible pagination and record schema contract.
    openapi_spec = json.loads((DATA / "openapi.json").read_text())
    cfg = yaml.safe_load((DATA / "pipeline_config.yaml").read_text())
    state = json.loads((DATA / "previous_state.json").read_text())
    retry_log = read_jsonl(DATA / "retry_log.jsonl")
    replay_pages = [row["replays"] for row in retry_log if row.get("result") == "success" and row.get("replays")]
    cutoff = parse(state["watermark"]) - timedelta(hours=cfg["late_arrival_hours"])
    skipped = {"deleted": [], "too_old": [], "wrong_currency": [], "deduped": [], "retry_replayed": replay_pages}
    records = []
    for path in sorted((DATA / "pages").glob("page_*.json")):
        page = json.loads(path.read_text())
        source_page = page["page"]
        for rec in page["records"]:
            if parse(rec["updated_at"]) < cutoff:
                skipped["too_old"].append(rec["event_id"])
                continue
            if rec["currency"] != cfg["currency"]:
                skipped["wrong_currency"].append(rec["event_id"])
                continue
            if rec["status"] in cfg["drop_statuses"]:
                skipped["deleted"].append(rec["event_id"])
                continue
            normalized = dict(rec)
            normalized["source_page"] = source_page
            normalized["amount_usd"] = round(rec["amount_cents"] / 100.0, 2)
            normalized["status"] = cfg["status_map"].get(rec["status"], rec["status"])
            records.append(normalized)
    latest = {}
    for rec in records:
        key = rec[cfg["dedupe_key"]]
        if key in latest and key not in skipped["deduped"]:
            skipped["deduped"].append(key)
        if key not in latest or parse(rec["updated_at"]) > parse(latest[key]["updated_at"]):
            latest[key] = rec
    rows = sorted(latest.values(), key=lambda r: r["event_id"])
    columns = ["event_id", "account_id", "updated_at", "amount_cents", "amount_usd", "currency", "status", "source_page"]
    pd.DataFrame([{k: r[k] for k in columns} for r in rows]).to_parquet("events.parquet", index=False)
    watermark = max(r["updated_at"] for r in rows)
    Path("checkpoint.json").write_text(json.dumps({"cursor": None, "watermark": watermark}, indent=2), encoding="utf-8")
    Path("ingest_report.json").write_text(json.dumps({"included_event_ids": [r["event_id"] for r in rows], "skipped": skipped, "late_arrival_hours": cfg["late_arrival_hours"], "openapi_cursor_field": openapi_spec["pagination"]["cursor_field"], "openapi_schema": openapi_spec["schema"], "retry_log_entries": len(retry_log)}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
