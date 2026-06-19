#!/usr/bin/env python3
"""Extract feature importance table from model_report.pdf and save top 10."""

import pdfplumber
import pandas as pd

frames = []

with pdfplumber.open("../environment/data/model_report.pdf") as pdf:
    for page_no, page in enumerate(pdf.pages, start=1):
        tables = page.extract_tables()
        for table in tables:
            if not table or len(table) < 2:
                continue
            header = table[0]
            # Check if this is the feature importance table
            if header is None:
                continue
            header_clean = [str(h).strip() if h else "" for h in header]
            if "Feature" in header_clean and "Importance" in header_clean:
                df = pd.DataFrame(table[1:], columns=header_clean)
                df["source_page"] = page_no
                frames.append(df)

if not frames:
    raise ValueError("Feature importance table not found in model_report.pdf")

combined = pd.concat(frames, ignore_index=True)

# Strip empty/footnote rows: keep only rows where Importance is numeric
combined["Importance"] = pd.to_numeric(combined["Importance"], errors="coerce")
combined = combined.dropna(subset=["Importance"])

# Also drop rows where Feature is empty or None
combined = combined[combined["Feature"].notna()]
combined = combined[combined["Feature"].str.strip() != ""]

# Sort descending by Importance and take top 10
top10 = combined.sort_values("Importance", ascending=False).head(10)

# Keep only relevant columns
output = top10[["Feature", "Importance"]].reset_index(drop=True)

# Save to CSV
output.to_csv("top10_features.csv", index=False)
print("Saved top10_features.csv")
print(output.to_string())
