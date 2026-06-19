"""M3: Synthetic tabular dataset for binary classification with mixed features."""
import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)
OUT = Path("environment/data")
OUT.mkdir(parents=True, exist_ok=True)

N_TRAIN = 5000
N_TEST = 1500
N_TOTAL = N_TRAIN + N_TEST
N_NUMERIC = 15
N_CATEGORICAL = 5

# --- Latent factors for correlated numeric features ---
n_latent = 5
latent = np.random.randn(N_TOTAL, n_latent)
W = np.random.randn(n_latent, N_NUMERIC) * 0.8
numeric = latent @ W + np.random.randn(N_TOTAL, N_NUMERIC) * 0.5

# Apply different scales to numeric features
scales = np.array([1, 10, 100, 0.1, 50, 5, 1000, 0.01, 25, 200, 3, 0.5, 75, 15, 8])
numeric = numeric * scales

numeric_names = [
    "age", "income", "spend_monthly", "click_rate", "session_count",
    "loyalty_score", "total_value", "bounce_rate", "pages_per_visit",
    "balance", "recency_days", "discount_usage", "support_calls",
    "avg_order_value", "engagement_index",
]

# --- Categorical features ---
cat_choices = {
    "region": ["north", "south", "east", "west", "central"],
    "channel": ["organic", "paid", "referral", "direct", "social"],
    "device": ["mobile", "desktop", "tablet"],
    "plan": ["free", "basic", "premium", "enterprise"],
    "segment": ["new", "active", "dormant", "churned", "vip"],
}

cat_data = {}
for name, choices in cat_choices.items():
    cat_data[name] = np.random.choice(choices, size=N_TOTAL)

# --- Binary target with ~40% positive rate ---
# Use a mix of latent factors and some categorical signal
logit = (
    1.0 * latent[:, 0]
    + 0.7 * latent[:, 1]
    - 0.5 * latent[:, 2]
    + 0.4 * latent[:, 3]
    + 0.3 * latent[:, 4]
)
# Add categorical signal
logit += np.where(np.isin(cat_data["plan"], ["premium", "enterprise"]), 0.8, -0.3)
logit += np.where(cat_data["segment"] == "vip", 0.6, 0.0)
logit += np.where(cat_data["channel"] == "organic", 0.3, -0.1)
# Shift to get ~40% positive rate
logit -= 0.3

prob = 1 / (1 + np.exp(-logit))
target = (np.random.rand(N_TOTAL) < prob).astype(int)

print(f"M3: positive rate = {target.mean():.3f}")

# --- Assemble DataFrame ---
df = pd.DataFrame(numeric, columns=numeric_names)
for name, values in cat_data.items():
    df[name] = values
df["target"] = target
df["sample_id"] = np.arange(N_TOTAL)

# --- Inject ~8% missing values into some numeric features ---
rng = np.random.RandomState(42)
for col in ["income", "spend_monthly", "bounce_rate", "total_value",
            "support_calls", "avg_order_value"]:
    mask = rng.rand(N_TOTAL) < 0.08
    df.loc[mask, col] = np.nan

# --- Split ---
train = df.iloc[:N_TRAIN].reset_index(drop=True)
test = df.iloc[N_TRAIN:].reset_index(drop=True)

# --- Save ---
train.to_csv(OUT / "train.csv", index=False)
test.to_csv(OUT / "test.csv", index=False)

# Ground truth for test (hidden from agent)
gt = test[["sample_id", "target"]].copy()
Path("tests").mkdir(parents=True, exist_ok=True)
gt.to_csv(Path("tests/.ground_truth_predictions.csv"), index=False)

print(f"M3: generated {len(train)} train + {len(test)} test -> {OUT}")
print(f"    numeric: {N_NUMERIC}, categorical: {N_CATEGORICAL}")
print(f"    train positive rate: {train['target'].mean():.3f}")
print(f"    test  positive rate: {test['target'].mean():.3f}")
