import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# --- Load and parse ---
events = pd.read_csv("../environment/data/card_transactions.csv", parse_dates=["ts"])
events = events.sort_values(["card_id", "ts"])

# --- Fixed reference date (snapshot) ---
ref = events["ts"].max()

# --- Base aggregation per card ---
agg = events.groupby("card_id").agg(
    frequency=("amount", "size"),
    monetary_sum=("amount", "sum"),
).fillna(0.0)

# --- Rolling window features using cutoff-based filtering (§A pattern) ---
for w in (7, 30):
    cutoff = ref - pd.Timedelta(days=w)
    win = events[events["ts"] >= cutoff].groupby("card_id")["amount"]
    agg[f"cnt_{w}d"] = win.size()
    agg[f"sum_{w}d"] = win.sum()

agg = agg.fillna(0.0).reset_index()

# --- Flag high-risk cards: cnt_7d > 95th percentile ---
threshold_95 = np.percentile(agg["cnt_7d"].values, 95)
agg["high_risk"] = agg["cnt_7d"] > threshold_95

# --- Determine dominant merchant_category per card ---
def dominant_category(series):
    vc = series.value_counts()
    # Break ties alphabetically
    max_count = vc.max()
    candidates = sorted(vc[vc == max_count].index.tolist())
    return candidates[0]

card_category = events.groupby("card_id")["merchant_category"].apply(dominant_category).reset_index()
card_category.columns = ["card_id", "dominant_category"]

agg = agg.merge(card_category, on="card_id", how="left")

# --- Save card_features.csv ---
output_cols = ["card_id", "cnt_7d", "sum_7d", "cnt_30d", "sum_30d", "high_risk"]
agg[output_cols].to_csv("card_features.csv", index=False)

# --- Bar chart: high-risk cards by merchant_category ---
high_risk_df = agg[agg["high_risk"]].copy()
category_counts = high_risk_df.groupby("dominant_category").size().sort_index()

fig, ax = plt.subplots(figsize=(8, 5))
category_counts.plot(kind="bar", ax=ax, color="steelblue", edgecolor="black")
ax.set_title("High-Risk Cards by Merchant Category")
ax.set_xlabel("Merchant Category")
ax.set_ylabel("Count of High-Risk Cards")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("velocity_chart.png", dpi=100)
plt.close()

# --- Compute summary statistics ---
total_cards = len(agg)
high_risk_count = int(agg["high_risk"].sum())
threshold_rounded = round(float(threshold_95), 2)
mean_cnt_7d = round(float(agg["cnt_7d"].mean()), 2)
mean_sum_7d = round(float(agg["sum_7d"].mean()), 2)

# --- Write Markdown report ---
report_lines = [
    "# Transaction Velocity Anomaly Report",
    "",
    "![High-Risk Cards by Merchant Category](velocity_chart.png)",
    "",
    "## Summary Statistics",
    "",
    "| Metric | Value |",
    "|---|---|",
    f"| Total Cards | {total_cards} |",
    f"| High-Risk Cards | {high_risk_count} |",
    f"| 95th Pct cnt_7d Threshold | {threshold_rounded:.2f} |",
    f"| Mean cnt_7d | {mean_cnt_7d:.2f} |",
    f"| Mean sum_7d | {mean_sum_7d:.2f} |",
    "",
]

with open("velocity_report.md", "w") as f:
    f.write("\n".join(report_lines))

print("Done. Output files: card_features.csv, velocity_chart.png, velocity_report.md")
print(f"Total cards: {total_cards}, High-risk: {high_risk_count}, Threshold: {threshold_rounded}")
