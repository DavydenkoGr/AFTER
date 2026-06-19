# Incremental API Ingest

Build local incremental ingestion artifacts from captured paginated API pages.
The OpenAPI spec, retry log, and pipeline config disagree on cursor semantics and
late-arriving records.

## Inputs
- `environment/data/openapi.json`
- `environment/data/pages/`
- `environment/data/pipeline_config.yaml`
- `environment/data/previous_state.json`
- `environment/data/retry_log.jsonl`

## Task
Infer pagination, retry/replay, and watermark behavior; normalize events;
validate currency and statuses; update the checkpoint; and explain
skipped/replayed records.

## Rules (contract reminder)

Visible inputs are authoritative. The pipeline must follow these rules
exactly so its outputs match the hidden ground truth:

- **Pagination order.** Walk `pages/page_*.json` in lexicographic order of
  file name (`page_1`, `page_2`, `page_2_retry`, `page_3`, …).
- **Retry / replay.** A row in `retry_log.jsonl` with `result == "success"`
  and a non-empty `replays` field means the listed `replays` page was the
  failed attempt that the current page supersedes. The replayed page id is
  reported under the `retry_replayed` skip bucket (see below) and its
  records still pass through normal filtering — the retried page's records
  may overwrite earlier ones via per-`event_id` deduplication, which is
  the only deduplication step.
- **Filtering order per record** (first hit wins):
  1. `updated_at < watermark − late_arrival_hours` → `too_old`
  2. `currency != pipeline_config.currency` → `wrong_currency`
  3. `status` in `pipeline_config.drop_statuses` → `deleted`
- **Normalization (kept records).**
  - `amount_usd = round(amount_cents / 100.0, 2)`
  - `status = pipeline_config.status_map.get(status, status)`
  - `source_page` = the `page` field of the source JSON page object.
- **Dedup.** Per `pipeline_config.dedupe_key` (here `event_id`), keep the
  record with the latest `updated_at`. Every event_id that loses dedup is
  reported under the `deduped` skip bucket exactly once.
- **Watermark.** New watermark = the maximum `updated_at` over included
  (post-dedup) records.
- **Cursor.** When the final page reports `next_cursor: null`, the source
  is exhausted; emit `cursor: null` in the checkpoint.

## Outputs

- `events.parquet` — one row per accepted, deduplicated event, sorted by
  `event_id` ascending. Required columns (exact names):
  `event_id`, `account_id`, `updated_at`, `amount_cents`, `amount_usd`,
  `currency`, `status`, `source_page`.
- `checkpoint.json` — a JSON object `{"cursor": <str|null>, "watermark":
  <ISO-8601 string>}`. `cursor` is `null` once the API is exhausted; the
  watermark is the latest `updated_at` retained in `events.parquet`.
- `ingest_report.json` — a JSON object with at least:
  - `included_event_ids` (list[str]) — same order as `events.parquet`
    (i.e. sorted by `event_id`).
  - `skipped` (object) — categorical buckets keyed by:
    `deleted`, `too_old`, `wrong_currency`, `deduped`, `retry_replayed`.
    Each value is a list. `deleted` / `too_old` / `wrong_currency` /
    `deduped` hold `event_id` strings; `retry_replayed` holds the
    `page` ids that were superseded by a retry success row.
  - `late_arrival_hours` (int) — echoed from `pipeline_config.yaml`.
  - `retry_log_entries` (int) — total non-empty lines in
    `retry_log.jsonl` (both attempts, not just successes).
  Additional keys (e.g. `openapi_cursor_field`) are allowed.
