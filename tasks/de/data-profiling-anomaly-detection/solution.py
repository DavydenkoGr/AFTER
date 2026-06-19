"""DE-M2: Data profiling and anomaly detection on sensor data."""
import pandas as pd
import numpy as np
import json

# Read input from environment/data/
df = pd.read_csv("../environment/data/sensor_data.csv")

METRICS = ["temperature", "humidity", "pressure", "voltage"]
SENSORS = sorted(df["sensor_id"].unique())

# 1. Profiling
profile = {}
for sid in SENSORS:
    sensor_df = df[df["sensor_id"] == sid].copy()
    profile[sid] = {}
    for metric in METRICS:
        vals = sensor_df[metric].dropna()
        profile[sid][metric] = {
            "mean": float(vals.mean()),
            "std": float(vals.std()),
            "min": float(vals.min()),
            "max": float(vals.max()),
            "null_count": int(sensor_df[metric].isna().sum()),
        }

# Write profile to output/ (cwd is output/)
with open("profile.json", "w") as f:
    json.dump(profile, f, indent=2)

# 2. Anomaly detection
anomalies = {"point": [], "drift": [], "variance": []}

for sid in SENSORS:
    sensor_df = df[df["sensor_id"] == sid].copy().reset_index(drop=True)
    
    for metric in METRICS:
        vals = sensor_df[metric].values
        series = pd.Series(vals)
        clean_vals = series.dropna()
        # Rolling stats need a contiguous non-NaN series so the ~1% null
        # injection doesn't poison every window — operate on the
        # NaN-dropped series with its index reset.
        clean_series = clean_vals.reset_index(drop=True)

        if len(clean_vals) < 100:
            continue

        # Compute robust baseline using median and MAD (more resistant to outliers)
        baseline_median = clean_vals.median()
        mad = (clean_vals - baseline_median).abs().median()
        # Convert MAD to std equivalent (for normal distribution)
        baseline_std = mad * 1.4826 if mad > 0 else clean_vals.std()
        baseline_mean = clean_vals.mean()

        if baseline_std == 0:
            continue

        # Point anomalies: > 4 sigma from baseline mean
        for row_idx, val in enumerate(vals):
            if pd.notna(val):
                z_score = abs(val - baseline_mean) / baseline_std
                if z_score > 4:
                    anomalies["point"].append({
                        "row_idx": int(row_idx),
                        "sensor_id": sid,
                        "metric": metric,
                        "value": float(val)
                    })

        # Rolling window anomalies (window=1000)
        window_size = 1000
        if len(clean_series) >= window_size:
            # Drift anomalies: rolling mean deviates > 2 sigma from baseline
            rolling_mean = clean_series.rolling(window=window_size, min_periods=window_size).mean()
            drift_deviation = (rolling_mean - baseline_mean).abs()
            drift_mask = drift_deviation > 2 * baseline_std
            
            # Find contiguous drift regions
            drift_indices = drift_mask[drift_mask].index.tolist()
            if drift_indices:
                groups = []
                current_group = [drift_indices[0]]
                for i in range(1, len(drift_indices)):
                    if drift_indices[i] == drift_indices[i-1] + 1:
                        current_group.append(drift_indices[i])
                    else:
                        groups.append(current_group)
                        current_group = [drift_indices[i]]
                groups.append(current_group)
                
                for group in groups:
                    start_idx = group[0] - window_size + 1
                    end_idx = group[-1]
                    anomalies["drift"].append({
                        "sensor_id": sid,
                        "metric": metric,
                        "start_idx": int(max(0, start_idx)),
                        "end_idx": int(end_idx)
                    })
            
            # Variance anomalies: rolling std > 2.5 * robust baseline std
            # Use a slightly higher threshold to avoid false positives
            rolling_std = clean_series.rolling(window=window_size, min_periods=window_size).std()
            var_mask = rolling_std > 2.5 * baseline_std
            
            # Find contiguous variance regions
            var_indices = var_mask[var_mask].index.tolist()
            if var_indices:
                groups = []
                current_group = [var_indices[0]]
                for i in range(1, len(var_indices)):
                    if var_indices[i] == var_indices[i-1] + 1:
                        current_group.append(var_indices[i])
                    else:
                        groups.append(current_group)
                        current_group = [var_indices[i]]
                groups.append(current_group)
                
                for group in groups:
                    start_idx = group[0] - window_size + 1
                    end_idx = group[-1]
                    anomalies["variance"].append({
                        "sensor_id": sid,
                        "metric": metric,
                        "start_idx": int(max(0, start_idx)),
                        "end_idx": int(end_idx)
                    })

# Write anomalies to output/
with open("anomalies.json", "w") as f:
    json.dump(anomalies, f, indent=2)

# 3. Anomaly summary
sensors_with_anomalies = set()
for anom_list in anomalies.values():
    for anom in anom_list:
        sensors_with_anomalies.add(anom["sensor_id"])

summary = {
    "total_point": len(anomalies["point"]),
    "total_drift": len(anomalies["drift"]),
    "total_variance": len(anomalies["variance"]),
    "sensors_with_anomalies": sorted(list(sensors_with_anomalies))
}

# Write summary to output/
with open("anomaly_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print(f"Profiling complete: {len(SENSORS)} sensors")
print(f"Anomalies detected: {len(anomalies['point'])} point, {len(anomalies['drift'])} drift, {len(anomalies['variance'])} variance")