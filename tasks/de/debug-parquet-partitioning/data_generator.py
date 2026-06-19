#!/usr/bin/env python3
"""Generate sample_events.json and partition_writer.py for the debugging task."""
import json
import os
import random
from pathlib import Path

# Ensure environment/data/ exists
env_data = Path("environment/data")
env_data.mkdir(parents=True, exist_ok=True)

random.seed(42)

# Generate sample_events.json with events spanning exactly two UTC dates
# Date 1: 2024-03-15, Date 2: 2024-03-16
# Bug scenario: some timestamps use +00:00 suffix (UTC-aware), others are naive
# The buggy pipeline will fail to parse one format, producing empty partitions

events = []

# Events on 2024-03-15 UTC — naive timestamps (no timezone suffix)
for i in range(8):
    hour = random.randint(0, 22)
    minute = random.randint(0, 59)
    second = random.randint(0, 59)
    events.append({
        "timestamp": f"2024-03-15T{hour:02d}:{minute:02d}:{second:02d}",
        "event_type": random.choice(["click", "view", "purchase"]),
        "user_id": random.randint(1000, 9999),
        "value": round(random.uniform(1.0, 500.0), 2)
    })

# Events on 2024-03-16 UTC — timezone-aware timestamps with +00:00
for i in range(7):
    hour = random.randint(0, 22)
    minute = random.randint(0, 59)
    second = random.randint(0, 59)
    events.append({
        "timestamp": f"2024-03-16T{hour:02d}:{minute:02d}:{second:02d}+00:00",
        "event_type": random.choice(["click", "view", "purchase"]),
        "user_id": random.randint(1000, 9999),
        "value": round(random.uniform(1.0, 500.0), 2)
    })

# Shuffle so dates are interleaved
random.shuffle(events)

with open(env_data / "sample_events.json", "w") as f:
    json.dump(events, f, indent=2)

print(f"Created sample_events.json with {len(events)} events")
print("  - 8 events on 2024-03-15 (naive timestamps)")
print("  - 7 events on 2024-03-16 (UTC-aware timestamps with +00:00)")

# Also write the BUGGY partition_writer.py that the solver must diagnose
buggy_code = '''
import json
import os
import pyarrow as pa
import pyarrow.parquet as pq
from datetime import datetime

def extract_event_date(timestamp_str):
    """Extract UTC date from timestamp string."""
    # BUG: strptime format only handles naive timestamps.
    # Timestamps with +00:00 suffix will raise ValueError and return None.
    try:
        dt = datetime.strptime(timestamp_str, "%Y-%m-%dT%H:%M:%S")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        return None  # silently drops records with timezone-aware timestamps

def run():
    with open("sample_events.json") as f:
        events = json.load(f)

    partitions = {}
    for ev in events:
        date_key = extract_event_date(ev["timestamp"])
        if date_key is None:
            continue  # silently skip — this is the bug
        if date_key not in partitions:
            partitions[date_key] = []
        partitions[date_key].append(ev)

    os.makedirs("output_partitions", exist_ok=True)
    for date_key, rows in partitions.items():
        part_dir = os.path.join("output_partitions", f"event_date={date_key}")
        os.makedirs(part_dir, exist_ok=True)
        table = pa.table({
            "timestamp": pa.array([r["timestamp"] for r in rows]),
            "event_type": pa.array([r["event_type"] for r in rows]),
            "user_id": pa.array([r["user_id"] for r in rows]),
            "value": pa.array([r["value"] for r in rows]),
            "event_date": pa.array([date_key] * len(rows)),
        })
        pq.write_table(table, os.path.join(part_dir, "part-0.parquet"))

    dates_written = sorted(partitions.keys())
    print(f"Wrote {len(dates_written)} partitions: {', '.join(dates_written)}")

if __name__ == "__main__":
    run()
'''

with open(env_data / "partition_writer.py", "w") as f:
    f.write(buggy_code)

print("Created partition_writer.py (contains the buggy date extraction)")
