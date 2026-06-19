# Data Profiling and Anomaly Detection

You are given a file `environment/data/sensor_data.csv` — 100,000 rows of sensor readings.

Columns: `timestamp`, `sensor_id` (10 sensors: S0–S9), `temperature`, `humidity`, `pressure`, `voltage`.

## Task

1. **Profiling.** For each sensor, compute statistics for each metric (`temperature`, `humidity`, `pressure`, `voltage`): `mean`, `std`, `min`, `max`, `null_count`.

2. **Anomaly detection.** Find three types of anomalies:

   - **Point anomalies:** individual values deviating from the sensor's mean by more than 4 sigma (4σ).
   - **Drift anomalies:** rolling mean (window = 1000 rows for the given sensor) deviates from the sensor's overall mean by more than 2σ.
   - **Variance anomalies:** rolling standard deviation (window = 1000 rows) exceeds twice the sensor's overall standard deviation. Note: the mean may remain normal, but the variance spikes sharply.

3. Data is sorted by `timestamp` within each sensor. Compute rolling windows over the rows of a given sensor in `timestamp` order.

## Output Files

- `profile.json` — statistics per sensor and metric:
  ```json
  {
    "S0": {
      "temperature": {"mean": 22.1, "std": 2.0, "min": 15.3, "max": 29.8, "null_count": 12},
      ...
    },
    ...
  }
  ```

- `anomalies.json` — detected anomalies:
  ```json
  {
    "point": [
      {"row_idx": 1234, "sensor_id": "S2", "metric": "temperature", "value": 45.6},
      ...
    ],
    "drift": [
      {"sensor_id": "S7", "metric": "humidity", "start_idx": 7000, "end_idx": 8500},
      ...
    ],
    "variance": [
      {"sensor_id": "S3", "metric": "pressure", "start_idx": 3000, "end_idx": 5000},
      ...
    ]
  }
  ```
  `row_idx` — row index within the given sensor's data. `start_idx` / `end_idx` — row range within the given sensor's data.

- `anomaly_summary.json`:
  ```json
  {
    "total_point": 42,
    "total_drift": 1,
    "total_variance": 1,
    "sensors_with_anomalies": ["S2", "S3", "S5", "S7"]
  }
  ```
