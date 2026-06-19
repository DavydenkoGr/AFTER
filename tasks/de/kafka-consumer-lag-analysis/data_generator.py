#!/usr/bin/env python3
"""Generate consumer_lag.csv directly in environment/data/."""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(42)

# Configuration
groups = ['group-alpha', 'group-beta', 'group-gamma']
partitions = [0, 1, 2, 3]
n_minutes = 120  # 2 hours of data

base_time = datetime(2024, 1, 15, 8, 0, 0)

rows = []

for minute in range(n_minutes):
    ts = base_time + timedelta(minutes=minute)
    for group in groups:
        for partition in partitions:
            if group == 'group-alpha':
                # Normal-ish lag, low values
                lag = int(rng.gamma(shape=2.0, scale=50.0))
            elif group == 'group-beta':
                # Moderate lag with some spikes
                lag = int(rng.gamma(shape=3.0, scale=80.0))
            else:  # group-gamma — injected elevated lag
                # Heavily elevated lag to ensure significant difference
                lag = int(rng.gamma(shape=5.0, scale=300.0))
            lag = max(0, lag)
            rows.append({
                'timestamp': ts.isoformat(),
                'consumer_group': group,
                'partition': partition,
                'lag': lag
            })

df = pd.DataFrame(rows)
df.to_csv(_ENV_DATA / 'consumer_lag.csv', index=False)
print(f'Created consumer_lag.csv with {len(df)} rows')
print(f'Groups: {df["consumer_group"].unique().tolist()}')
print(f'Partitions: {sorted(df["partition"].unique().tolist())}')
print(f'Lag stats by group:')
print(df.groupby('consumer_group')['lag'].describe())
