import json
import pandas as pd
from pathlib import Path


# --- predictions.csv ---

def test_predictions_exist():
    assert Path("output/predictions.csv").exists(), "predictions.csv not found"

def test_predictions_format():
    df = pd.read_csv("output/predictions.csv")
    assert "sample_id" in df.columns, "missing sample_id column"
    assert "prediction" in df.columns, "missing prediction column"
    assert len(df) == 1500, f"expected 1500 rows, got {len(df)}"

def test_predictions_range():
    df = pd.read_csv("output/predictions.csv")
    assert df["prediction"].between(0, 1).all(), "predictions must be in [0, 1]"

def test_roc_auc():
    df = pd.read_csv("output/predictions.csv")
    gt = pd.read_csv("tests/.ground_truth_predictions.csv")
    merged = pd.merge(df, gt, on="sample_id")
    from sklearn.metrics import roc_auc_score
    auc = roc_auc_score(merged["target"], merged["prediction"])
    assert auc > 0.68, f"roc_auc={auc:.4f} < 0.68"

# --- model_config.json ---

def test_model_config_exists():
    path = Path("output/model_config.json")
    assert path.exists(), "model_config.json not found"
    cfg = json.load(open(path))
    required = {"preset_name", "n_quantiles", "embedding_dim", "hidden_size", "learning_rate", "n_epochs"}
    missing = required - set(cfg.keys())
    assert not missing, f"model_config.json missing keys: {missing}"

def test_model_config_values():
    cfg = json.load(open("output/model_config.json"))
    name = cfg["preset_name"].lower()
    assert "nn" in name, f"preset_name should contain 'NN', got '{cfg['preset_name']}'"
    assert cfg["n_quantiles"] > 0, "n_quantiles must be positive"
    assert cfg["embedding_dim"] > 0, "embedding_dim must be positive"

# --- metrics.json ---

def test_metrics_exist():
    path = Path("output/metrics.json")
    assert path.exists(), "metrics.json not found"
    m = json.load(open(path))
    required = {"roc_auc_train", "roc_auc_valid", "logloss_valid"}
    missing = required - set(m.keys())
    assert not missing, f"metrics.json missing keys: {missing}"

def test_metrics_values():
    m = json.load(open("output/metrics.json"))
    assert m["roc_auc_valid"] > 0.68, f"roc_auc_valid={m['roc_auc_valid']:.4f} < 0.68"
    assert m["logloss_valid"] < 1.0, f"logloss_valid={m['logloss_valid']:.4f} >= 1.0"
