"""H3: Synthetic tabular regression dataset with nonlinear target for custom NN task."""
import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)
OUT = Path("environment/data")
OUT.mkdir(parents=True, exist_ok=True)
for stale in ("predictions.csv", "custom_model.py", "comparison.json", "model_config.json"):
    path = OUT / stale
    if path.exists():
        path.unlink()

N_TRAIN = 6000
N_TEST = 2000
N_TOTAL = N_TRAIN + N_TEST
N_NUM = 20
N_CAT = 8

# --- Numeric features ---
X_num = np.random.randn(N_TOTAL, N_NUM)

# --- Categorical features ---
cat_pools = [
    ["alpha", "beta", "gamma", "delta", "epsilon"],
    ["red", "green", "blue", "yellow"],
    ["low", "medium", "high"],
    ["type_A", "type_B", "type_C", "type_D", "type_E", "type_F"],
    ["north", "south", "east", "west"],
    ["small", "large"],
    ["yes", "no", "maybe"],
    ["cat_I", "cat_II", "cat_III", "cat_IV"],
]

X_cat = np.column_stack([
    np.random.choice(pool, size=N_TOTAL) for pool in cat_pools
])

# --- Nonlinear target ---
# Interactions
z1 = X_num[:, 0] * X_num[:, 1] - X_num[:, 2] ** 2
# Polynomial terms
z2 = 0.5 * X_num[:, 3] ** 3 - 1.5 * X_num[:, 4] ** 2 + X_num[:, 5]
# Trigonometric transforms
z3 = 2.0 * np.sin(X_num[:, 6] + X_num[:, 7]) + np.cos(X_num[:, 8] * np.pi)
# More interactions among other features
z4 = np.tanh(X_num[:, 9] * X_num[:, 10]) + np.abs(X_num[:, 11] - X_num[:, 12])
# Latent categorical effect (encode a few categoricals numerically)
cat_effect = np.zeros(N_TOTAL)
for i, val in enumerate(X_cat[:, 0]):
    cat_effect[i] += {"alpha": 1.0, "beta": -0.5, "gamma": 0.3, "delta": -1.2, "epsilon": 0.8}[val]
for i, val in enumerate(X_cat[:, 2]):
    cat_effect[i] += {"low": -1.0, "medium": 0.0, "high": 1.5}[val]

signal = z1 + z2 + z3 + z4 + cat_effect

# Add noise (SNR ~10)
signal_std = np.std(signal)
noise_std = signal_std / 10.0
noise = np.random.randn(N_TOTAL) * noise_std
target = signal + noise

# --- Build DataFrame ---
df = pd.DataFrame(X_num, columns=[f"num_{i}" for i in range(N_NUM)])
for j in range(N_CAT):
    df[f"cat_{j}"] = X_cat[:, j]
df["target"] = target
df["sample_id"] = np.arange(N_TOTAL)

# --- Inject ~5% missing values in some numeric and categorical features ---
rng = np.random.RandomState(42)
for col in [f"num_{i}" for i in range(N_NUM)]:
    mask = rng.rand(N_TOTAL) < 0.05
    df.loc[mask, col] = np.nan
for col in [f"cat_{j}" for j in range(N_CAT)]:
    mask = rng.rand(N_TOTAL) < 0.05
    df.loc[mask, col] = np.nan

# --- Split train / test ---
train = df.iloc[:N_TRAIN].reset_index(drop=True)
test = df.iloc[N_TRAIN:].reset_index(drop=True)

# Save ground truth (hidden from agent)
ground_truth = test[["sample_id", "target"]].copy()
ground_truth.to_csv("tests/.ground_truth_predictions.csv", index=False)

# Remove target from test
test_out = test.drop(columns=["target"])

train.to_csv(OUT / "train.csv", index=False)
test_out.to_csv(OUT / "test.csv", index=False)

print(f"H3: generated train={len(train)}, test={len(test_out)} -> {OUT}")
print(f"    numeric features: {N_NUM}, categorical features: {N_CAT}")
print(f"    target mean={target[:N_TRAIN].mean():.3f}, std={target[:N_TRAIN].std():.3f}")
