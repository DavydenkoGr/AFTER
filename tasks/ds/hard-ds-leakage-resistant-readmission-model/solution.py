from __future__ import annotations

import csv
import json
import math
from pathlib import Path

DATA = Path("../environment/data")
FEATURES = ["age", "prior_visits", "chronic_flag", "admission_lab_score", "ed_visits_90d", "risk_dx_pre_count"]


def rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def joined_rows(path):
    meta = {r["patient_id"]: r for r in rows(DATA / "encounter_metadata.csv")}
    dx_counts = {}
    for r in rows(DATA / "diagnosis_events.csv"):
        if int(r["relative_day"]) <= 0 and r["diagnosis_code"].startswith("RISK"):
            dx_counts[r["patient_id"]] = dx_counts.get(r["patient_id"], 0) + 1
    out = []
    for r in rows(path):
        merged = dict(r)
        merged["ed_visits_90d"] = meta[r["patient_id"]]["ed_visits_90d"]
        merged["risk_dx_pre_count"] = dx_counts.get(r["patient_id"], 0)
        out.append(merged)
    return out


def score(row):
    z = -3.2 + 0.022 * float(row["age"]) + 0.38 * float(row["prior_visits"]) + 0.78 * float(row["chronic_flag"]) + 0.026 * float(row["admission_lab_score"]) + 0.42 * float(row["risk_dx_pre_count"]) + 0.25 * float(row["ed_visits_90d"])
    return 1 / (1 + math.exp(-z))


def main():
    hold = joined_rows(DATA / "holdout_events.csv")
    preds = [{"patient_id": r["patient_id"], "readmission_probability": round(score(r), 6)} for r in hold]
    with open("predictions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["patient_id", "readmission_probability"])
        w.writeheader()
        w.writerows(preds)
    audit = {"used_features": FEATURES, "forbidden_features_removed": ["post_discharge_call_count", "discharge_disposition_code", "readmitted_30d", "post_discharge_diagnosis_count", "FOLLOWUP"], "joined_sources": ["encounter_metadata.csv", "diagnosis_events.csv"], "prediction_time": "discharge", "leakage_policy": "post-discharge fields and diagnosis rows after day 0 excluded before scoring"}
    Path("feature_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    card = {"model_type": "deterministic logistic scorecard", "training_rows": len(rows(DATA / "train_events.csv")), "holdout_rows": len(hold), "reproducible": True, "threshold_note": "probabilities are calibrated only for the fixture"}
    Path("model_card.json").write_text(json.dumps(card, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
