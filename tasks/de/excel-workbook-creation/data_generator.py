#!/usr/bin/env python3
"""Generate pipeline_metrics.json input file.

Writes directly to environment/data/ per convention.
"""
import json
import random
from datetime import date, timedelta
from pathlib import Path

# Ensure environment/data/ exists
env_data = Path("environment/data")
env_data.mkdir(parents=True, exist_ok=True)

random.seed(42)

partitions = [
    {"name": "alpha", "num_runs": 7},
    {"name": "beta",  "num_runs": 5},
    {"name": "gamma", "num_runs": 6},
    {"name": "delta", "num_runs": 4},
]

start_date = date(2024, 1, 1)

data = {"partitions": []}

for p in partitions:
    runs = []
    for i in range(p["num_runs"]):
        run_date = start_date + timedelta(days=i)
        rows_processed = random.randint(1000, 50000)
        duration_sec = round(random.uniform(10.0, 300.0), 2)
        error_count = random.randint(0, 20)
        runs.append({
            "date": run_date.isoformat(),
            "rows_processed": rows_processed,
            "duration_sec": duration_sec,
            "error_count": error_count
        })
    data["partitions"].append({"name": p["name"], "runs": runs})

with open("environment/data/pipeline_metrics.json", "w") as f:
    json.dump(data, f, indent=2)

print("Created: environment/data/pipeline_metrics.json")
print(f"Partitions: {[p['name'] for p in data['partitions']]}")
for p in data['partitions']:
    print(f"  {p['name']}: {len(p['runs'])} runs")
