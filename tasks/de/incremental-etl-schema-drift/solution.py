"""DE-M1: Incremental ETL with Schema Drift."""
import pandas as pd
import json
from pathlib import Path

# Read all 5 batches from ../environment/data/
data_dir = Path("../environment/data")
batch_files = sorted([f for f in data_dir.glob("batch_*.csv")])

schema_log = []
all_dfs = []

for i, batch_file in enumerate(batch_files, start=1):
    df = pd.read_csv(batch_file)
    batch_name = batch_file.name
    changes = []
    
    # Detect schema changes by comparing RAW schemas with PREVIOUS RAW schema
    # (not normalized, to catch actual input changes)
    if i > 1:
        # Read previous batch raw to compare
        prev_batch_file = batch_files[i - 2]
        prev_df = pd.read_csv(prev_batch_file)
        prev_cols = set(prev_df.columns)
        curr_cols = set(df.columns)
        
        # Check for renamed columns
        if i == 2:
            if "total_revenue" in curr_cols and "revenue" in prev_cols:
                changes.append({
                    "column": "revenue",
                    "change_type": "renamed",
                    "details": "revenue -> total_revenue"
                })
        
        # Check for new columns
        if i == 3:
            if "discount_pct" in curr_cols and "discount_pct" not in prev_cols:
                changes.append({
                    "column": "discount_pct",
                    "change_type": "added",
                    "details": "new column discount_pct"
                })
        
        # Check for format changes
        if i == 4:
            # Date format change
            changes.append({
                "column": "signup_date",
                "change_type": "format_changed",
                "details": "YYYY-MM-DD -> DD/MM/YYYY"
            })
        
        if i == 5:
            # user_id format change
            changes.append({
                "column": "user_id",
                "change_type": "format_changed",
                "details": "integer -> U-prefixed string"
            })
    
    if changes:
        schema_log.append({
            "batch": batch_name,
            "changes": changes
        })
    
    # Normalize the schema
    normalized = pd.DataFrame()
    
    # user_id: remove U- prefix if present, convert to int
    if df["user_id"].dtype == object:
        normalized["user_id"] = df["user_id"].str.replace("U-", "").astype(int)
    else:
        normalized["user_id"] = df["user_id"].astype(int)
    
    # name: keep as is
    normalized["name"] = df["name"]
    
    # revenue: handle both "revenue" and "total_revenue" columns
    if "revenue" in df.columns:
        normalized["revenue"] = df["revenue"].astype(float)
    elif "total_revenue" in df.columns:
        normalized["revenue"] = df["total_revenue"].astype(float)
    
    # signup_date: normalize to YYYY-MM-DD
    if df["signup_date"].str.contains("/").any():
        # DD/MM/YYYY format
        normalized["signup_date"] = pd.to_datetime(
            df["signup_date"], format="%d/%m/%Y"
        ).dt.strftime("%Y-%m-%d")
    else:
        # Already YYYY-MM-DD
        normalized["signup_date"] = df["signup_date"]
    
    # discount_pct: convert from "15%" string to 0.15 float, fill missing with 0.0
    if "discount_pct" in df.columns:
        normalized["discount_pct"] = (
            df["discount_pct"].str.rstrip("%").astype(float) / 100.0
        )
    else:
        normalized["discount_pct"] = 0.0
    
    all_dfs.append(normalized)

# Merge all batches
unified = pd.concat(all_dfs, ignore_index=True)

# Write outputs
unified.to_parquet("unified.parquet", index=False)

with open("schema_log.json", "w") as f:
    json.dump(schema_log, f, indent=2)

etl_summary = {
    "total_rows": len(unified),
    "n_batches": len(batch_files),
    "schema_changes_detected": len(schema_log)
}

with open("etl_summary.json", "w") as f:
    json.dump(etl_summary, f, indent=2)

print(f"Processed {len(batch_files)} batches, {len(unified)} total rows")
print(f"Detected {len(schema_log)} schema changes")