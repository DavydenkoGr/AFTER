import json, pandas as pd
from pathlib import Path

def test_forecast_exists():
    assert Path("output/forecast.csv").exists()

def test_forecast_shape():
    df = pd.read_csv("output/forecast.csv")
    assert set(df.columns) >= {"store_id", "date", "actual", "predicted"}
    assert len(df) == 280, f"expected 10×28=280, got {len(df)}"

def test_forecast_positive():
    df = pd.read_csv("output/forecast.csv")
    assert (df["predicted"] >= 0).all()

def test_mean_smape():
    m = json.load(open("output/metrics.json"))
    assert m["mean_smape"] < 35, f"mean_smape={m['mean_smape']:.1f}% >= 35%"

def test_per_store():
    m = json.load(open("output/metrics.json"))
    assert len(m.get("per_store", {})) == 10

def test_feature_importance():
    fi = json.load(open("output/feature_importance.json"))
    assert len(fi) >= 5
