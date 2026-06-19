import pandas as pd
import numpy as np

# Load and sort per cross-cutting rules
events = pd.read_csv("../environment/data/events.csv", parse_dates=["ts"]).sort_values(["entity_id", "ts"])

# Fixed snapshot reference
ref = events["ts"].max()

# --- §A: RFM + base aggregate features ---
agg = events.groupby("entity_id").agg(
    recency_days=("ts", lambda s: (ref - s.max()).days),
    frequency=("amount", "size"),
    monetary_sum=("amount", "sum"),
    monetary_mean=("amount", "mean"),
    amount_std=("amount", "std"),
    active_days=("ts", lambda s: s.dt.normalize().nunique()),
).fillna(0.0)

# Rolling windows: counts and sums in last 7 / 30 / 90 days
for w in (7, 30, 90):
    cutoff = ref - pd.Timedelta(days=w)
    win = events[events["ts"] >= cutoff].groupby("entity_id")["amount"]
    agg[f"cnt_{w}d"] = win.size()
    agg[f"sum_{w}d"] = win.sum()

agg = agg.fillna(0.0).reset_index()

# --- §B: Lag features per entity (no cross-entity leakage) ---
g = events.groupby("entity_id")
events["amount_lag1"] = g["amount"].shift(1)
events["amount_lag3"] = g["amount"].shift(3)
events["delta_secs"] = g["ts"].diff().dt.total_seconds()

# Take the last row per entity to get the most recent lag values
last_events = events.groupby("entity_id").last()[["amount_lag1", "amount_lag3", "delta_secs"]]
last_events = last_events.fillna(0.0).reset_index()

# Join lag features to entity table
agg = agg.merge(last_events, on="entity_id", how="left")
agg[["amount_lag1", "amount_lag3", "delta_secs"]] = agg[["amount_lag1", "amount_lag3", "delta_secs"]].fillna(0.0)

# Churn label: no activity in final 30 days
agg["churn"] = (agg["recency_days"] > 30).astype(int)

# Save entity features as parquet
agg.to_parquet("entity_features.parquet", index=False)

# --- Chronological train/test split ---
# Sort entities by their most recent transaction timestamp
last_ts = events.groupby("entity_id")["ts"].max().reset_index().rename(columns={"ts": "last_ts"})
agg_sorted = agg.merge(last_ts, on="entity_id", how="left").sort_values("last_ts").reset_index(drop=True)

n = len(agg_sorted)
train_size = int(n * 0.8)

train_df = agg_sorted.iloc[:train_size].drop(columns=["last_ts"]).reset_index(drop=True)
test_df = agg_sorted.iloc[train_size:].drop(columns=["last_ts"]).reset_index(drop=True)

train_df.to_parquet("train.parquet", index=False)
test_df.to_parquet("test.parquet", index=False)

print(f"entity_features.parquet: {len(agg)} rows")
print(f"train.parquet: {len(train_df)} rows")
print(f"test.parquet: {len(test_df)} rows")
print(f"Churn rate: {agg['churn'].mean():.3f}")
