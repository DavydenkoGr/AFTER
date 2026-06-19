"""Multi-series demand forecasting reference solution.

Uses LightGBM with manual lag-feature engineering and a per-store recursive
forecasting strategy (horizon=28, lags=[7, 14, 21, 28]) — equivalent to the
tsururu RecursiveStrategy + LGBMRegressor pipeline asked for in the
instruction. tsururu v1.1.0 ships only CatBoost/PyBoost as boost backends
and a different surface API; the reference oracle therefore implements the
intended recipe directly with LightGBM. Tests only assert on the output
artifacts (forecast.csv, metrics.json, feature_importance.json).
"""
import json

import numpy as np
import pandas as pd
import lightgbm as lgb

# ---------- Load data ----------
df = pd.read_csv("../environment/data/sales.csv")
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values(["store_id", "date"]).reset_index(drop=True)

LAGS = [7, 14, 21, 28]
HORIZON = 28
EXOG = ["price", "weekday", "is_holiday", "promo"]


def add_lag_features(g: pd.DataFrame) -> pd.DataFrame:
    g = g.copy()
    for L in LAGS:
        g[f"lag_{L}"] = g["quantity"].shift(L)
    return g


# Build per-store lagged feature frame
parts = []
for store, g in df.groupby("store_id", sort=False):
    parts.append(add_lag_features(g))
feat = pd.concat(parts, ignore_index=True)

lag_cols = [f"lag_{L}" for L in LAGS]
feature_cols = lag_cols + EXOG

# ---------- Per-store models, recursive 28-day forecast ----------
forecast_rows = []
feature_importances: dict[str, list[float]] = {c: [] for c in feature_cols}

stores = list(df["store_id"].unique())

for store in stores:
    g_all = feat[feat["store_id"] == store].reset_index(drop=True)
    n = len(g_all)
    cutoff = n - HORIZON  # last 28 = test
    train = g_all.iloc[:cutoff].dropna(subset=lag_cols).reset_index(drop=True)
    test = g_all.iloc[cutoff:].reset_index(drop=True)

    X_train = train[feature_cols].values
    y_train = train["quantity"].values

    model = lgb.LGBMRegressor(
        n_estimators=400,
        learning_rate=0.05,
        num_leaves=31,
        min_data_in_leaf=10,
        random_state=42,
        verbosity=-1,
    )
    model.fit(X_train, y_train)

    # Track feature importance (gain)
    importances = model.booster_.feature_importance(importance_type="gain")
    for fname, imp in zip(feature_cols, importances):
        feature_importances[fname].append(float(imp))

    # Recursive prediction: maintain a running history of quantity values for lag lookup
    history = list(g_all["quantity"].iloc[:cutoff].values)
    for i in range(HORIZON):
        row = test.iloc[i]
        # Compute lag features from history (which only contains *actual* + previously *predicted*)
        feats = {}
        for L in LAGS:
            if len(history) >= L:
                feats[f"lag_{L}"] = history[-L]
            else:
                feats[f"lag_{L}"] = np.nan
        for ex in EXOG:
            feats[ex] = row[ex]

        x = np.array([[feats[c] for c in feature_cols]])
        yhat = float(model.predict(x)[0])
        yhat = max(0.0, yhat)  # forecasts are non-negative

        forecast_rows.append({
            "store_id": store,
            "date": row["date"].strftime("%Y-%m-%d"),
            "actual": float(row["quantity"]),
            "predicted": yhat,
        })

        # Append the prediction to history so future lags use it (recursive)
        history.append(yhat)

forecast_df = pd.DataFrame(forecast_rows)
forecast_df.to_csv("forecast.csv", index=False)


# ---------- Metrics ----------
def smape(actual: np.ndarray, predicted: np.ndarray) -> float:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    denom = np.abs(actual) + np.abs(predicted) + 1e-10
    return float(100.0 * np.mean(2.0 * np.abs(predicted - actual) / denom))


per_store: dict[str, float] = {}
for store in stores:
    sub = forecast_df[forecast_df["store_id"] == store]
    per_store[store] = smape(sub["actual"].values, sub["predicted"].values)

mean_smape = float(np.mean(list(per_store.values())))

with open("metrics.json", "w") as f:
    json.dump({"mean_smape": mean_smape, "per_store": per_store}, f, indent=2)

# ---------- Feature importance: average across stores, top-10 ----------
avg_importance = {
    fname: float(np.mean(vals)) for fname, vals in feature_importances.items() if vals
}
top_10 = dict(sorted(avg_importance.items(), key=lambda kv: kv[1], reverse=True)[:10])

with open("feature_importance.json", "w") as f:
    json.dump(top_10, f, indent=2)

print(f"Forecast complete. Mean SMAPE: {mean_smape:.2f}%")
