
import atexit as _sb_atexit
import sys as _sb_sys
from pathlib import Path as _sb_Path


class _SbBenchOutputTee:
    def __init__(self, *streams):
        self._streams = streams

    def write(self, data):
        for stream in self._streams:
            stream.write(data)
        return len(data)

    def flush(self):
        for stream in self._streams:
            stream.flush()

    @property
    def encoding(self):
        return getattr(_sb_sys.__stdout__, "encoding", "utf-8")


def _capture_output(artifact_name):
    output_dir = _sb_Path.cwd() if _sb_Path.cwd().name == "output" else _sb_Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    artifact = output_dir / artifact_name
    stream = artifact.open("w", encoding="utf-8")
    _sb_sys.stdout = _SbBenchOutputTee(_sb_sys.stdout, stream)
    _sb_atexit.register(stream.flush)


if __name__ == "__main__":
    _capture_output('partition_summary.txt')

import json
import os
import shutil
import pyarrow as pa
import pyarrow.parquet as pq
from datetime import datetime, timezone


def extract_event_date(timestamp_str: str) -> str:
    """
    Extract UTC date from an ISO-8601 timestamp string.

    Handles both:
      - Naive timestamps: "2024-03-15T10:30:00"
      - UTC-aware timestamps: "2024-03-16T08:15:00+00:00"

    Root cause of the bug in partition_writer.py:
      strptime with format "%Y-%m-%dT%H:%M:%S" raises ValueError for
      timestamps that include a UTC offset (+00:00), causing those records
      to be silently dropped (return None) and their partition directories
      to be created but left empty.

    Fix: use datetime.fromisoformat() which handles both formats in
    Python 3.7+ and correctly parses the +00:00 suffix.
    """
    # datetime.fromisoformat handles both naive and UTC-offset formats
    dt = datetime.fromisoformat(timestamp_str)
    # Normalize to UTC: if tz-aware, convert; if naive, treat as UTC
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt.strftime("%Y-%m-%d")


def run():
    with open("../environment/data/sample_events.json") as f:
        events = json.load(f)

    # Clean previous output to avoid stale artifacts
    if os.path.exists("output_partitions"):
        shutil.rmtree("output_partitions")
    os.makedirs("output_partitions", exist_ok=True)

    # Group events by UTC date
    partitions: dict[str, list] = {}
    for ev in events:
        date_key = extract_event_date(ev["timestamp"])
        partitions.setdefault(date_key, []).append(ev)

    # Write each partition as a Parquet file
    for date_key, rows in partitions.items():
        part_dir = os.path.join("output_partitions", f"event_date={date_key}")
        os.makedirs(part_dir, exist_ok=True)
        table = pa.table({
            "timestamp": pa.array([r["timestamp"] for r in rows], type=pa.string()),
            "event_type": pa.array([r["event_type"] for r in rows], type=pa.string()),
            "user_id": pa.array([r["user_id"] for r in rows], type=pa.int64()),
            "value": pa.array([r["value"] for r in rows], type=pa.float64()),
            "event_date": pa.array([date_key] * len(rows), type=pa.string()),
        })
        pq.write_table(table, os.path.join(part_dir, "part-0.parquet"))

    dates_written = sorted(partitions.keys())
    print(f"Wrote {len(dates_written)} partitions: {', '.join(dates_written)}")


if __name__ == "__main__":
    run()
