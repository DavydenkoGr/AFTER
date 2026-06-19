# Segmentation Profile Workbook

## Problem Statement

You are given no input files. Generate synthetic customer data, cluster it, and produce an Excel workbook with two sheets that meets the structural requirements described below.

## Data Generation

Create a synthetic dataset of **200 customers** with the following four numeric features (use `random_state=42` for reproducibility):

- `age`: integers drawn from a normal distribution (mean=40, std=12), clipped to [18, 80]
- `annual_spend`: floats drawn from a normal distribution (mean=5000, std=2000), clipped to [500, 15000]
- `visit_frequency`: integers drawn from a normal distribution (mean=20, std=8), clipped to [1, 60]
- `satisfaction_score`: floats drawn from a normal distribution (mean=3.5, std=1.0), clipped to [1.0, 5.0]

## Clustering

Run K-Means clustering with **4 clusters** (`random_state=42`, `n_init=10`) on the four features. Assign each customer a cluster label (0–3).

## Output Workbook: `segmentation_profiles.xlsx`

The workbook must contain exactly **two sheets** in this order:

### Sheet 1: `Profiles`

This sheet holds per-cluster summary statistics. It must contain:

- A **header row** (row 1) with exactly these column names in order:
  `Cluster`, `Count`, `AvgAge`, `AvgAnnualSpend`, `AvgVisitFrequency`, `AvgSatisfactionScore`
- **4 data rows** (rows 2–5), one per cluster, sorted by cluster label (0, 1, 2, 3)
- Each row contains: the integer cluster label, the integer count of customers in that cluster, and the mean values of the four features (rounded to 2 decimal places)
- The sheet must be formatted as an **Excel Table** (a structured table object embedded in the workbook) with:
  - `displayName` set to `ClusterProfiles`
  - The table reference covering all header + data rows (rows 1–5, columns A–F)
  - A **totals row** enabled on the table, with the `average` totals function applied to the `AvgAge`, `AvgAnnualSpend`, `AvgVisitFrequency`, and `AvgSatisfactionScore` columns, and the `count` totals function applied to the `Count` column; the `Cluster` column has no totals function

### Sheet 2: `RawData`

This sheet holds the raw cluster assignments. It must contain:

- A **header row** (row 1) with columns: `CustomerID`, `age`, `annual_spend`, `visit_frequency`, `satisfaction_score`, `Cluster`
- **200 data rows** (rows 2–201), one per customer, with `CustomerID` as integers 1–200
- Feature values rounded to 2 decimal places; `Cluster` as an integer

## Verification Requirements

After saving, the workbook must be reopenable and the `Profiles` sheet must expose the table named `ClusterProfiles` through the workbook's table registry, with the correct reference range `A1:F5`.

## Constraints

- Output file: `segmentation_profiles.xlsx`
- No input files are needed
- All numeric values in the `Profiles` sheet must be actual numbers (not strings)
- The Excel Table must be a proper structured table object, not just styled cells
