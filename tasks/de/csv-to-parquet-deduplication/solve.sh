#!/usr/bin/env bash
set -euo pipefail
TASK_ROOT="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$TASK_ROOT/output"
cd "$TASK_ROOT/output"
python3 "$TASK_ROOT/solution.py" \
    "../environment/data/sample_events.csv" \
    "events_deduped.parquet"
