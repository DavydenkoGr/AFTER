import json
from pathlib import Path


def test_profile_has_all_sensors():
    p = Path("output/profile.json")
    assert p.exists(), "profile.json not found"
    profile = json.load(open(p))
    expected = {f"S{i}" for i in range(10)}
    assert set(profile.keys()) == expected, (
        f"expected sensors {expected}, got {set(profile.keys())}"
    )


def test_anomalies_has_all_keys():
    p = Path("output/anomalies.json")
    assert p.exists(), "anomalies.json not found"
    anomalies = json.load(open(p))
    for key in ("point", "drift", "variance"):
        assert key in anomalies, f"missing key '{key}' in anomalies.json"
        assert isinstance(anomalies[key], list), f"anomalies['{key}'] should be a list"


def test_point_anomalies_for_s2_and_s5():
    anomalies = json.load(open("output/anomalies.json"))
    point_sensors = {a["sensor_id"] for a in anomalies["point"]}
    assert "S2" in point_sensors, "point anomalies not detected for sensor S2"
    assert "S5" in point_sensors, "point anomalies not detected for sensor S5"


def test_variance_anomalies_detected():
    """Catches the variance trap — must detect at least 1 variance anomaly."""
    anomalies = json.load(open("output/anomalies.json"))
    assert len(anomalies["variance"]) >= 1, (
        "no variance anomalies detected — check for variance shifts, not just mean shifts"
    )


def test_profile_statistics_plausible():
    """Profile statistics must be numerically plausible (not zeros or constants)."""
    profile = json.load(open("output/profile.json"))
    metrics = ["temperature", "humidity", "pressure", "voltage"]
    # Known approximate baselines from data generator
    expected_ranges = {
        "temperature": (15.0, 30.0),
        "humidity": (40.0, 70.0),
        "pressure": (990.0, 1040.0),
        "voltage": (2.5, 4.0),
    }
    for sid in ["S0", "S1", "S2"]:
        for m in metrics:
            stats = profile[sid][m]
            lo, hi = expected_ranges[m]
            assert lo <= stats["mean"] <= hi, (
                f"{sid}/{m} mean={stats['mean']} outside expected range [{lo}, {hi}]"
            )
            assert stats["std"] > 0, f"{sid}/{m} std should be > 0"
            assert stats["min"] < stats["mean"] < stats["max"], (
                f"{sid}/{m} min/mean/max ordering violated"
            )


def test_drift_anomalies_detected():
    """Must detect at least 1 drift anomaly (injected in S7/humidity)."""
    anomalies = json.load(open("output/anomalies.json"))
    assert len(anomalies["drift"]) >= 1, (
        "no drift anomalies detected — check rolling mean vs overall mean"
    )
    drift_sensors = {a["sensor_id"] for a in anomalies["drift"]}
    assert "S7" in drift_sensors, (
        "drift anomaly not detected for sensor S7 — expected humidity drift"
    )


def test_anomaly_summary_sensors():
    p = Path("output/anomaly_summary.json")
    assert p.exists(), "anomaly_summary.json not found"
    summary = json.load(open(p))
    sensors = summary.get("sensors_with_anomalies", [])
    assert len(sensors) >= 3, (
        f"expected at least 3 anomalous sensors, got {len(sensors)}: {sensors}"
    )
