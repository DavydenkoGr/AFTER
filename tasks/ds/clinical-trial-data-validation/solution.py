import json
import pandas as pd
import pandera as pa
from datetime import date

# ── 1. Construct synthetic clinical trial DataFrame with deliberate violations ──

data = {
    "patient_id":     [1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1002],
    "age":            [34,   72,   19,   -5,   88,   45,   60,   29,   55,   41],
    "dosage_mg":      [10.0, 50.0, 0.5,  25.0, 75.0, 110.0,5.0,  0.0,  30.0, 20.0],
    "response_score": [7.5,  3.2,  9.1,  5.0,  11.0, 6.3,  -1.0, 4.4,  8.8,  2.1],
    "treatment_arm":  ["placebo", "low_dose", "high_dose", "medium_dose",
                       "placebo", "low_dose", "high_dose", "placebo",
                       "experimental", "low_dose"],
    "visit_date":     ["2024-01-10", "2024-01-11", "2024-01-12", "2024-01-13",
                       "2024-01-14", "2024-01-15", "2024-01-16", None,
                       "2024-01-18", "2024-01-19"],
}

df = pd.DataFrame(data)

# ── 2. Define pandera schema ──

schema = pa.DataFrameSchema(
    {
        "patient_id":     pa.Column(int,   checks=pa.Check.gt(0)),
        "age":            pa.Column(int,   checks=pa.Check.in_range(18, 85)),
        "dosage_mg":      pa.Column(float, checks=pa.Check.in_range(0.5, 100.0)),
        "response_score": pa.Column(float, checks=pa.Check.in_range(0.0, 10.0)),
        "treatment_arm":  pa.Column(str,   checks=pa.Check.isin(["placebo", "low_dose", "high_dose"])),
        "visit_date":     pa.Column(str,   nullable=False),
    },
    coerce=False,
)

# ── 3. Helper: convert numpy scalars / NaT / NaN to native Python ──

def to_native(value):
    if pd.isna(value) if not isinstance(value, (list, dict)) else False:
        return None
    if hasattr(value, "item"):
        return value.item()
    return value

# ── 4. Row-by-row lazy validation ──

violations = []
bad_rows = set()

for idx in range(len(df)):
    row = df.iloc[[idx]].reset_index(drop=True)
    try:
        schema.validate(row, lazy=True)
    except pa.errors.SchemaErrors as exc:
        for _, fc in exc.failure_cases.iterrows():
            violations.append({
                "row_index": idx,
                "column":    str(fc.get("column", "")),
                "check":     str(fc.get("check", "")),
                "value":     to_native(fc.get("failure_case")),
            })
            bad_rows.add(idx)

# ── 5. Separate uniqueness pass for patient_id ──

for idx in df[df["patient_id"].duplicated(keep="first")].index:
    violations.append({
        "row_index": int(idx),
        "column":    "patient_id",
        "check":     "field_uniqueness",
        "value":     to_native(df.at[idx, "patient_id"]),
    })
    bad_rows.add(int(idx))

# ── 6. Write violations.json ──

with open("violations.json", "w") as f:
    json.dump(violations, f, ensure_ascii=False, indent=2)

# ── 7. Write clean_data.csv ──

clean_df = df.drop(index=list(bad_rows)).reset_index(drop=True)
clean_df.to_csv("clean_data.csv", index=False)

print(f"Total violations: {len(violations)}")
print(f"Bad rows: {sorted(bad_rows)}")
print(f"Clean rows: {len(clean_df)}")
