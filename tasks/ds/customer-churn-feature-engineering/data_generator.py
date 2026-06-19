#!/usr/bin/env python3
"""data_generator (restored from SkillStorage gen_files.py).

Runs the original LLM-generated data-generation logic and writes all
generated files directly to environment/data/.
"""
import pandas as pd
import numpy as np
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

# === BEGIN ORIGINAL GEN_FILES ===
rng = np.random.default_rng(42)

n_entities = 200
n_events = 4000

entity_ids = [f"cust_{i:04d}" for i in range(n_entities)]

# Assign each event a random entity
event_entities = rng.choice(entity_ids, size=n_events)

# Generate timestamps spanning 12 months
start = pd.Timestamp("2023-01-01")
end = pd.Timestamp("2023-12-31 23:59:59")
total_seconds = int((end - start).total_seconds())
offsets = rng.integers(0, total_seconds, size=n_events)
timestamps = [start + pd.Timedelta(seconds=int(s)) for s in offsets]

# Generate amounts (log-normal)
amounts = rng.lognormal(mean=3.5, sigma=1.2, size=n_events).round(2)

# Ensure some entities have only 1 transaction (edge case for std)
for i in range(5):
    single_entity = f"cust_{190 + i:04d}"
    mask = event_entities == single_entity
    # Keep only one event for these entities
    indices = np.where(mask)[0]
    if len(indices) > 1:
        # Remove all but one
        event_entities[indices[1:]] = f"cust_{i:04d}"  # reassign to another entity

# Ensure some entities have no activity in last 30 days (churned)
ref_ts = end
for i in range(10):
    churn_entity = f"cust_{100 + i:04d}"
    mask = event_entities == churn_entity
    indices = np.where(mask)[0]
    if len(indices) > 0:
        # Push all their events to before last 30 days
        cutoff = ref_ts - pd.Timedelta(days=31)
        cutoff_secs = int((cutoff - start).total_seconds())
        new_offsets = rng.integers(0, max(1, cutoff_secs), size=len(indices))
        for j, idx in enumerate(indices):
            timestamps[idx] = start + pd.Timedelta(seconds=int(new_offsets[j]))

df = pd.DataFrame({
    "entity_id": event_entities,
    "ts": timestamps,
    "amount": amounts,
})

# Shuffle rows to simulate unordered input
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

df.to_csv(_ENV_DATA / "events.csv", index=False)
print(f"Created events.csv with {len(df)} rows and {df['entity_id'].nunique()} unique entities")
print(f"Date range: {df['ts'].min()} to {df['ts'].max()}")

# === END ORIGINAL GEN_FILES ===
