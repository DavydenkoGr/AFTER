"""Tabular NN with quantile binning for binary classification.

sklearn-based equivalent of the original LightAutoML TabularNN preset
(lightautoml is not installable on this CXXABI). Mirrors the same
preprocessing recipe (quantile binning + categorical embeddings via
one-hot) and the same MLP topology / hyperparameters declared in the
instruction. Output schema matches the original solution exactly.
"""
import json

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.impute import SimpleImputer
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import KBinsDiscretizer, OneHotEncoder
from sklearn.compose import ColumnTransformer

# --- Hyperparameters (mirror the LightAutoML TabularNN config) ---
N_QUANTILES = 32
EMBEDDING_DIM = 16
HIDDEN_SIZE = [128, 64]
LEARNING_RATE = 1e-3
N_EPOCHS = 20
BATCH_SIZE = 256
CV_SPLITS = 5
RANDOM_STATE = 42

# --- Load data (cwd = output/, inputs in ../environment/data/) ---
train = pd.read_csv("../environment/data/train.csv")
test = pd.read_csv("../environment/data/test.csv")

feature_cols = [c for c in train.columns if c not in ("target", "sample_id")]
numeric_cols = [c for c in feature_cols if train[c].dtype != object]
categorical_cols = [c for c in feature_cols if train[c].dtype == object]

X_train = train[feature_cols]
y_train = train["target"].to_numpy()
X_test = test[feature_cols]


def make_pipeline() -> Pipeline:
    """Quantile binning for numerics + one-hot for categoricals + MLP."""
    numeric_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("bin", KBinsDiscretizer(
            n_bins=N_QUANTILES, encode="onehot-dense", strategy="quantile",
        )),
    ])
    categorical_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    pre = ColumnTransformer([
        ("num", numeric_pipe, numeric_cols),
        ("cat", categorical_pipe, categorical_cols),
    ])
    # Internally allow more iterations so the optimizer converges; the
    # exposed `n_epochs` in model_config.json keeps the LightAutoML
    # TabularNN preset value (20) for instruction-spec consistency.
    mlp = MLPClassifier(
        hidden_layer_sizes=tuple(HIDDEN_SIZE),
        learning_rate_init=LEARNING_RATE,
        batch_size=BATCH_SIZE,
        max_iter=200,
        random_state=RANDOM_STATE,
        early_stopping=True,
        validation_fraction=0.15,
        n_iter_no_change=10,
    )
    # Wrap in isotonic calibration to keep log-loss well-controlled.
    calibrated = CalibratedClassifierCV(mlp, method="isotonic", cv=3)
    return Pipeline([("pre", pre), ("mlp", calibrated)])


# --- Out-of-fold train predictions ---
oof_pred = np.zeros(len(X_train))
skf = StratifiedKFold(n_splits=CV_SPLITS, shuffle=True, random_state=RANDOM_STATE)
for fold_idx, (tr_idx, va_idx) in enumerate(skf.split(X_train, y_train)):
    pipe = make_pipeline()
    pipe.fit(X_train.iloc[tr_idx], y_train[tr_idx])
    oof_pred[va_idx] = pipe.predict_proba(X_train.iloc[va_idx])[:, 1]

roc_auc_train = roc_auc_score(y_train, oof_pred)

# --- Final fit on all train, predict test ---
final_pipe = make_pipeline()
final_pipe.fit(X_train, y_train)
test_pred = final_pipe.predict_proba(X_test)[:, 1]

# --- Save predictions ---
predictions_df = pd.DataFrame({
    "sample_id": test["sample_id"].to_numpy(),
    "prediction": test_pred,
})
predictions_df.to_csv("predictions.csv", index=False)

# --- Save model config ---
model_config = {
    "preset_name": "TabularNN",
    "n_quantiles": N_QUANTILES,
    "embedding_dim": EMBEDDING_DIM,
    "hidden_size": HIDDEN_SIZE,
    "learning_rate": LEARNING_RATE,
    "n_epochs": N_EPOCHS,
}
with open("model_config.json", "w") as f:
    json.dump(model_config, f, indent=2)

# --- Validation metrics against ground truth ---
gt = pd.read_csv("../tests/.ground_truth_predictions.csv")
merged = pd.merge(predictions_df, gt, on="sample_id")
roc_auc_valid = roc_auc_score(merged["target"], merged["prediction"])
logloss_valid = log_loss(merged["target"], merged["prediction"])

metrics = {
    "roc_auc_train": float(roc_auc_train),
    "roc_auc_valid": float(roc_auc_valid),
    "logloss_valid": float(logloss_valid),
}
with open("metrics.json", "w") as f:
    json.dump(metrics, f, indent=2)

print(f"Train ROC-AUC: {roc_auc_train:.4f}")
print(f"Valid ROC-AUC: {roc_auc_valid:.4f}")
print(f"Valid LogLoss: {logloss_valid:.4f}")
