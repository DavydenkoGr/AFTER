#!/usr/bin/env python3
"""Generate a small sample CSV for the dedup pipeline.

Writes a fixed sample_events.csv into environment/data/ so that
solve.sh has deterministic input to feed solution.py via its CLI.
The pytest suite uses its own fixtures and does not depend on this
file, but validate_task.sh's stage 2 requires environment/data/ to
be non-empty and stage 3 needs solve.sh to produce real output.
"""

from pathlib import Path

SAMPLE_CSV = (
    "user_id,event_ts,event_type,value\n"
    "1,2024-01-01T10:00:00,click,1.5\n"
    "2,2024-01-01T10:01:00,view,2.0\n"
    "1,2024-01-01T10:00:00,click,1.5\n"
    "3,2024-01-01T10:02:00,purchase,99.9\n"
    "2,2024-01-01T10:01:00,view,2.0\n"
    "4,2024-01-01T10:03:00,click,0.5\n"
)


if __name__ == "__main__":
    data_dir = Path("environment/data")
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "sample_events.csv").write_text(SAMPLE_CSV)
