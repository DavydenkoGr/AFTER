# Debug Partitioned Parquet Write Producing Empty Partitions

## Problem Statement

You are given a pipeline script `environment/data/partition_writer.py` that reads raw JSON event logs from `environment/data/sample_events.json`, transforms them, and writes Parquet files partitioned by `event_date` into an output directory `output_partitions/`. The pipeline is silently producing empty directories for some date partitions — certain `event_date=YYYY-MM-DD/` subdirectories exist but contain no Parquet files.

Your task is to:
1. Diagnose why certain date partitions are empty (the bug is in the transform/date-extraction logic inside `environment/data/partition_writer.py`).
2. Fix the root cause so that every expected date partition contains at least one non-empty Parquet file.
3. Write the fixed pipeline to `solution.py` (a standalone script that reads `environment/data/sample_events.json` and writes the corrected partitioned output to `output_partitions/`).

## Input Format

`environment/data/sample_events.json` — a JSON array of event objects. Each event has at minimum:
- `"timestamp"` — an ISO-8601 datetime string (some entries include a UTC offset such as `+00:00`, others are naive)
- `"event_type"` — a string category
- `"user_id"` — an integer
- `"value"` — a numeric payload

Events span exactly **two distinct calendar dates** (in UTC). You can determine the expected date partitions by inspecting the timestamps.

## Output Format

The script must produce a directory `output_partitions/`. Inside it, for each distinct UTC date found in the data, there must be a subdirectory named `event_date=YYYY-MM-DD/` containing at least one Parquet file (`.parquet` extension) with a non-zero file size.

Additionally, the script must write a summary line to `partition_summary.txt` in the form:
```
Wrote N partitions: YYYY-MM-DD, YYYY-MM-DD
```
where N is the count of distinct date partitions written and the dates are listed in ascending order.

## Constraints

- The output directory `output_partitions/` must contain **exactly 2** `event_date=` subdirectories (one per distinct UTC date in the input).
- Every `event_date=` subdirectory must contain at least one `.parquet` file with size > 0 bytes.
- No records may be silently dropped: the total row count across all Parquet files must equal the total number of events in `environment/data/sample_events.json`.
- The fix must address the root cause of the empty-partition bug, not merely work around it.
- Use only the Python standard library plus `pyarrow` for Parquet I/O.

## Evaluation Output Contract

For benchmark verification, the textual result described above must be persisted as `partition_summary.txt`. The solution may also print the same text for interactive use, but pytest must verify the durable file artifact.
