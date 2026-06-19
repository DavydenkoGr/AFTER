import numpy as np
from sklearn.cluster import KMeans
from openpyxl import Workbook, load_workbook
from openpyxl.worksheet.table import Table, TableStyleInfo, TableColumn

# ── 1. Synthetic data ────────────────────────────────────────────────────────
rng = np.random.RandomState(42)
n = 200

age = rng.normal(40, 12, n).clip(18, 80).astype(int)
annual_spend = rng.normal(5000, 2000, n).clip(500, 15000)
visit_frequency = rng.normal(20, 8, n).clip(1, 60).astype(int)
satisfaction_score = rng.normal(3.5, 1.0, n).clip(1.0, 5.0)

X = np.column_stack([age, annual_spend, visit_frequency, satisfaction_score])

# ── 2. K-Means clustering ────────────────────────────────────────────────────
km = KMeans(n_clusters=4, random_state=42, n_init=10)
labels = km.fit_predict(X)

# ── 3. Per-cluster summary ───────────────────────────────────────────────────
clusters = sorted(set(labels))
profile_rows = []
for c in clusters:
    mask = labels == c
    count = int(mask.sum())
    avg_age = round(float(age[mask].mean()), 2)
    avg_spend = round(float(annual_spend[mask].mean()), 2)
    avg_visit = round(float(visit_frequency[mask].mean()), 2)
    avg_sat = round(float(satisfaction_score[mask].mean()), 2)
    profile_rows.append((c, count, avg_age, avg_spend, avg_visit, avg_sat))

# ── 4. Build workbook ────────────────────────────────────────────────────────
wb = Workbook()

# ── Sheet 1: Profiles ────────────────────────────────────────────────────────
ws_prof = wb.active
ws_prof.title = "Profiles"

headers = ["Cluster", "Count", "AvgAge", "AvgAnnualSpend",
           "AvgVisitFrequency", "AvgSatisfactionScore"]
ws_prof.append(headers)
for row in profile_rows:
    ws_prof.append(list(row))

# Create the Excel Table
tab = Table(displayName="ClusterProfiles", ref="A1:F5")
tab.tableStyleInfo = TableStyleInfo(
    name="TableStyleMedium9",
    showFirstColumn=False,
    showLastColumn=False,
    showRowStripes=True,
    showColumnStripes=False,
)

# Enable totals row
tab.totalsRowShown = True
tab.totalsRowCount = 1

# Configure table columns with totals functions
totals_config = [
    (1, "Cluster", None),
    (2, "Count", "count"),
    (3, "AvgAge", "average"),
    (4, "AvgAnnualSpend", "average"),
    (5, "AvgVisitFrequency", "average"),
    (6, "AvgSatisfactionScore", "average"),
]

for col_id, col_name, func in totals_config:
    tc = TableColumn(id=col_id, name=col_name)
    if func:
        tc.totalsRowFunction = func
    tab.tableColumns.append(tc)

ws_prof.add_table(tab)

# ── Sheet 2: RawData ─────────────────────────────────────────────────────────
ws_raw = wb.create_sheet(title="RawData")
raw_headers = ["CustomerID", "age", "annual_spend",
               "visit_frequency", "satisfaction_score", "Cluster"]
ws_raw.append(raw_headers)
for i in range(n):
    ws_raw.append([
        i + 1,
        int(age[i]),
        round(float(annual_spend[i]), 2),
        int(visit_frequency[i]),
        round(float(satisfaction_score[i]), 2),
        int(labels[i]),
    ])

# ── 5. Save ──────────────────────────────────────────────────────────────────
wb.save("segmentation_profiles.xlsx")

# ── 6. Verify by reopening ───────────────────────────────────────────────────
wb2 = load_workbook("segmentation_profiles.xlsx", data_only=False)
ws2 = wb2["Profiles"]
table_names = list(ws2.tables.keys())
assert "ClusterProfiles" in table_names, f"Table not found; got {table_names}"
assert ws2.tables["ClusterProfiles"].ref == "A1:F5", \
    f"Wrong ref: {ws2.tables['ClusterProfiles'].ref}"
print("Workbook saved and verified: segmentation_profiles.xlsx")
print(f"Tables in Profiles sheet: {table_names}")
