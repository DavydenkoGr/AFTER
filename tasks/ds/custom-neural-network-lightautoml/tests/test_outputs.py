import json
import pandas as pd
import numpy as np
import pytest
from pathlib import Path

DATA = Path("environment/data")
OUT = Path("output")


def test_predictions_exist():
    assert (OUT / "predictions.csv").exists(), "predictions.csv not found"


def test_predictions_format():
    df = pd.read_csv(OUT / "predictions.csv")
    assert "sample_id" in df.columns, "predictions.csv must have sample_id column"
    assert "prediction" in df.columns, "predictions.csv must have prediction column"
    assert len(df) == 2000, f"expected 2000 rows, got {len(df)}"


def test_predictions_finite():
    df = pd.read_csv(OUT / "predictions.csv")
    assert df["prediction"].notna().all(), "predictions contain NaN values"
    assert np.isfinite(df["prediction"].values).all(), "predictions contain non-finite values"


def test_custom_model_file():
    p = OUT / "custom_model.py"
    assert p.exists(), "custom_model.py not found"
    code = p.read_text()
    assert "class" in code, "custom_model.py must contain a class definition"
    assert "nn.Module" in code or "Module" in code, "custom model must inherit from nn.Module"


def test_custom_model_has_residual():
    code = (OUT / "custom_model.py").read_text().lower()
    assert "residual" in code or "skip" in code, (
        "custom_model.py must contain residual/skip connection logic"
    )


def test_custom_model_has_batchnorm():
    code = (OUT / "custom_model.py").read_text()
    assert "BatchNorm" in code or "batch_norm" in code or "batchnorm" in code.lower(), (
        "custom_model.py must use batch normalization"
    )


def test_custom_model_has_dropout():
    code = (OUT / "custom_model.py").read_text()
    assert "Dropout" in code or "dropout" in code, (
        "custom_model.py must use dropout"
    )


def test_comparison_exists():
    p = OUT / "comparison.json"
    assert p.exists(), "comparison.json not found"
    comp = json.loads(p.read_text())
    assert "custom_model" in comp, "comparison.json must have custom_model key"
    assert "default_model" in comp, "comparison.json must have default_model key"


def test_comparison_metrics():
    comp = json.loads((OUT / "comparison.json").read_text())
    for model_key in ("custom_model", "default_model"):
        m = comp[model_key]
        for metric in ("rmse", "mae", "r2"):
            assert metric in m, f"{model_key} missing metric '{metric}'"
        assert m["rmse"] > 0, f"{model_key} rmse must be positive"
        assert -1.0 < m["r2"] <= 1.0, f"{model_key} r2={m['r2']} out of reasonable range"


def test_custom_competitive():
    comp = json.loads((OUT / "comparison.json").read_text())
    custom_rmse = comp["custom_model"]["rmse"]
    default_rmse = comp["default_model"]["rmse"]
    assert custom_rmse <= 1.2 * default_rmse, (
        f"custom RMSE ({custom_rmse:.4f}) exceeds 1.2x default RMSE ({default_rmse:.4f})"
    )
    # Independent verification: check reported custom RMSE is plausible
    # by comparing predictions.csv against ground truth
    GT_PATH = Path("tests/.ground_truth_predictions.csv")
    if GT_PATH.exists():
        gt = pd.read_csv(GT_PATH)
        pred = pd.read_csv(OUT / "predictions.csv")
        merged = pred.merge(gt, on="sample_id", how="inner")
        actual_rmse = np.sqrt(((merged["prediction"] - merged["target"]) ** 2).mean())
        # Reported RMSE is on validation split, actual is on test — allow 50% tolerance
        assert actual_rmse < custom_rmse * 2.0, (
            f"Reported custom RMSE ({custom_rmse:.4f}) seems implausible vs "
            f"actual test RMSE ({actual_rmse:.4f})"
        )


def test_rmse_threshold():
    """Check custom model predictions against ground truth with a reasonable threshold."""
    GT_PATH = Path("tests/.ground_truth_predictions.csv")
    if not GT_PATH.exists():
        pytest.skip("ground truth file not available")

    gt = pd.read_csv(GT_PATH)
    pred = pd.read_csv(OUT / "predictions.csv")
    merged = pred.merge(gt, on="sample_id", how="inner")
    assert len(merged) == 2000, f"merge yielded {len(merged)} rows, expected 2000"

    rmse = np.sqrt(((merged["prediction"] - merged["target"]) ** 2).mean())
    # Threshold: target std is roughly known from data generation (signal_std ~ 2-4).
    # A reasonable model should get RMSE well below the target std.
    target_std = merged["target"].std()
    threshold = target_std * 0.8  # model should explain at least 20% of variance
    assert rmse < threshold, (
        f"RMSE vs ground truth ({rmse:.4f}) exceeds threshold ({threshold:.4f})"
    )


def test_model_config():
    p = OUT / "model_config.json"
    assert p.exists(), "model_config.json not found"
    cfg = json.loads(p.read_text())
    assert "architecture" in cfg, "model_config.json must have 'architecture' key"
    assert isinstance(cfg["architecture"], str), "architecture must be a string"
    assert "hidden_dims" in cfg, "model_config.json must have 'hidden_dims' key"
    assert isinstance(cfg["hidden_dims"], list), "hidden_dims must be a list"
    assert len(cfg["hidden_dims"]) >= 2, "hidden_dims must have at least 2 layers"
    assert "dropout_rate" in cfg, "model_config.json must have 'dropout_rate' key"
    assert 0 < cfg["dropout_rate"] < 1, f"dropout_rate={cfg['dropout_rate']} not in (0, 1)"
    assert cfg.get("has_residual") is True, "has_residual must be True"
    assert cfg.get("has_batchnorm") is True, "has_batchnorm must be True"
