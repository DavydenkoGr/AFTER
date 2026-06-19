"""DE-M1: Generate 5 CSV batches with progressive schema drift."""
import numpy as np
import pandas as pd
import json
from pathlib import Path

np.random.seed(42)
OUT = Path("environment/data")
OUT.mkdir(parents=True, exist_ok=True)

N_PER_BATCH = 200
N_BATCHES = 5

# --- Shared generators ---
first_names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace",
               "Hank", "Ivy", "Jack", "Karen", "Leo", "Mia", "Nick", "Olga",
               "Paul", "Quinn", "Rosa", "Sam", "Tina"]
last_names = ["Smith", "Lee", "Kim", "Brown", "Davis", "Wilson", "Clark",
              "Hall", "Allen", "Young", "King", "Wright", "Hill", "Scott", "Green"]

all_rows = []

for batch_idx in range(1, N_BATCHES + 1):
    rng = np.random.RandomState(42 + batch_idx)
    user_ids = list(range((batch_idx - 1) * N_PER_BATCH + 1,
                          batch_idx * N_PER_BATCH + 1))
    names = [f"{rng.choice(first_names)} {rng.choice(last_names)}"
             for _ in range(N_PER_BATCH)]
    revenues = np.round(rng.uniform(10, 5000, N_PER_BATCH), 2)

    # Dates: random dates in 2023
    base_date = pd.Timestamp("2023-01-01")
    dates = [base_date + pd.Timedelta(days=int(d))
             for d in rng.randint(0, 365, N_PER_BATCH)]

    df = pd.DataFrame()

    if batch_idx == 1:
        # Baseline schema
        df["user_id"] = user_ids
        df["name"] = names
        df["revenue"] = revenues
        df["signup_date"] = [d.strftime("%Y-%m-%d") for d in dates]

    elif batch_idx == 2:
        # Change: revenue renamed to total_revenue
        df["user_id"] = user_ids
        df["name"] = names
        df["total_revenue"] = revenues
        df["signup_date"] = [d.strftime("%Y-%m-%d") for d in dates]

    elif batch_idx == 3:
        # Change: new column discount_pct as strings like "15%"
        df["user_id"] = user_ids
        df["name"] = names
        df["total_revenue"] = revenues
        df["signup_date"] = [d.strftime("%Y-%m-%d") for d in dates]
        raw_pcts = np.round(rng.uniform(1, 30, N_PER_BATCH), 1)
        df["discount_pct"] = [f"{p}%" for p in raw_pcts]

    elif batch_idx == 4:
        # Change: signup_date format DD/MM/YYYY, discount_pct still string
        df["user_id"] = user_ids
        df["name"] = names
        df["total_revenue"] = revenues
        df["signup_date"] = [d.strftime("%d/%m/%Y") for d in dates]
        raw_pcts = np.round(rng.uniform(1, 30, N_PER_BATCH), 1)
        df["discount_pct"] = [f"{p}%" for p in raw_pcts]

    elif batch_idx == 5:
        # Change: user_id as "U-123" strings
        df["user_id"] = [f"U-{uid}" for uid in user_ids]
        df["name"] = names
        df["total_revenue"] = revenues
        df["signup_date"] = [d.strftime("%d/%m/%Y") for d in dates]
        raw_pcts = np.round(rng.uniform(1, 30, N_PER_BATCH), 1)
        df["discount_pct"] = [f"{p}%" for p in raw_pcts]

    fname = f"batch_{batch_idx:03d}.csv"
    df.to_csv(OUT / fname, index=False)
    print(f"DE-M1: generated {len(df)} rows -> {OUT / fname}")

    # Collect unified rows for ground truth
    row_data = pd.DataFrame()
    if batch_idx == 5:
        row_data["user_id"] = user_ids  # strip U- prefix
    else:
        row_data["user_id"] = user_ids
    row_data["name"] = names
    row_data["revenue"] = revenues
    row_data["signup_date"] = [d.strftime("%Y-%m-%d") for d in dates]
    if batch_idx >= 3:
        raw_pcts_gt = np.round(
            np.random.RandomState(42 + batch_idx).uniform(1, 30, N_PER_BATCH), 1
        )
        # Re-derive with same rng state as above
        rng2 = np.random.RandomState(42 + batch_idx)
        _ = list(range(N_PER_BATCH))  # user_ids - skip
        _ = [rng2.choice(first_names) for _ in range(N_PER_BATCH)]  # names - skip
        _ = [rng2.choice(last_names) for _ in range(N_PER_BATCH)]
        _ = rng2.uniform(10, 5000, N_PER_BATCH)  # revenues - skip
        _ = rng2.randint(0, 365, N_PER_BATCH)  # dates - skip
        gt_pcts = np.round(rng2.uniform(1, 30, N_PER_BATCH), 1)
        row_data["discount_pct"] = gt_pcts / 100.0
    else:
        row_data["discount_pct"] = 0.0
    all_rows.append(row_data)

# Ground truth summary
gt_summary = {
    "total_rows": N_PER_BATCH * N_BATCHES,
    "n_batches": N_BATCHES,
    "schema_changes_detected": 4
}
gt_path = Path("tests/.ground_truth_summary.json")
json.dump(gt_summary, open(gt_path, "w"), indent=2)
print(f"DE-M1: ground truth -> {gt_path}")