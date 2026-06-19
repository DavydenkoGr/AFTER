"""DE-M2: Generate sensor data with 3 types of injected anomalies."""
import numpy as np
import pandas as pd
import json
from pathlib import Path

np.random.seed(42)
OUT = Path("environment/data")
OUT.mkdir(parents=True, exist_ok=True)

N_TOTAL = 100_000
N_SENSORS = 10
N_PER_SENSOR = N_TOTAL // N_SENSORS  # 10000

# Baseline parameters per metric
BASELINES = {
    "temperature": (22.0, 2.0),
    "humidity": (55.0, 8.0),
    "pressure": (1013.0, 5.0),
    "voltage": (3.3, 0.1),
}

sensor_ids = [f"S{i}" for i in range(N_SENSORS)]
rng = np.random.RandomState(42)

rows = []
# Track anomalous sensors for ground truth
anomalous_sensors = set()

for si, sid in enumerate(sensor_ids):
    # Generate timestamps (sorted)
    base_ts = pd.Timestamp("2024-01-01")
    offsets = np.sort(rng.randint(0, 365 * 24 * 3600, N_PER_SENSOR))
    timestamps = [base_ts + pd.Timedelta(seconds=int(o)) for o in offsets]

    sensor_data = {"timestamp": timestamps, "sensor_id": [sid] * N_PER_SENSOR}

    for metric, (mu, sigma) in BASELINES.items():
        values = rng.normal(mu, sigma, N_PER_SENSOR)

        # --- Inject anomalies ---

        # Point anomalies: sensors S2 and S5 get temperature spikes
        if sid == "S2" and metric == "temperature":
            spike_indices = rng.choice(N_PER_SENSOR, size=20, replace=False)
            values[spike_indices] = mu + rng.uniform(5, 7, 20) * sigma
            anomalous_sensors.add(sid)

        if sid == "S5" and metric == "temperature":
            spike_indices = rng.choice(N_PER_SENSOR, size=20, replace=False)
            values[spike_indices] = mu - rng.uniform(5, 7, 20) * sigma
            anomalous_sensors.add(sid)

        # Drift anomaly: sensor S7 humidity drifts up in rows 7000-8500
        if sid == "S7" and metric == "humidity":
            drift_start, drift_end = 7000, 8500
            drift_amount = 50.0  # > 2 sigma after global std inflation
            values[drift_start:drift_end] += drift_amount
            anomalous_sensors.add(sid)

        # Variance anomaly (TRAP): sensor S3 pressure std jumps 5x in rows 3000-5000
        # Mean stays the same, but variance increases dramatically
        if sid == "S3" and metric == "pressure":
            var_start, var_end = 3000, 5000
            # Replace with high-variance data (same mean, 5x std)
            values[var_start:var_end] = rng.normal(mu, sigma * 5, var_end - var_start)
            anomalous_sensors.add(sid)

        # Inject ~1% nulls
        null_mask = rng.random(N_PER_SENSOR) < 0.01
        values = values.astype(object)
        values[null_mask] = None

        sensor_data[metric] = values

    sensor_df = pd.DataFrame(sensor_data)
    rows.append(sensor_df)

df = pd.concat(rows, ignore_index=True)
df.to_csv(OUT / "sensor_data.csv", index=False)
print(f"DE-M2: generated {len(df)} rows -> {OUT / 'sensor_data.csv'}")

# Ground truth summary
gt = {
    "sensors_with_anomalies": sorted(list(anomalous_sensors)),
    "has_point_anomalies": True,
    "has_drift_anomalies": True,
    "has_variance_anomalies": True,
    "total_rows": N_TOTAL,
    "n_sensors": N_SENSORS,
}
gt_path = Path("tests/.ground_truth_anomaly_summary.json")
json.dump(gt, open(gt_path, "w"), indent=2)
print(f"DE-M2: ground truth -> {gt_path}")
