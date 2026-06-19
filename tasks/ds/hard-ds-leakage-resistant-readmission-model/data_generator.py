from __future__ import annotations

import csv
import json
import random
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "environment" / "data"


def risk(age, visits, chronic, lab, risk_dx, ed_visits):
    score = -3.2 + 0.022 * age + 0.38 * visits + 0.78 * chronic + 0.026 * lab + 0.42 * risk_dx + 0.25 * ed_visits
    return 1 if score > 0.78 else 0


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    if DATA.exists():
        shutil.rmtree(DATA)
    DATA.mkdir(parents=True)
    random.seed(7)
    train = []
    hold = []
    meta = []
    dx = []
    labels = {}
    for prefix, n in [("T", 110), ("H", 42)]:
        for i in range(n):
            global_i = i if prefix == "T" else 200 + i
            pid = f"{prefix}{i:03d}"
            age = 35 + (global_i * 7) % 48
            visits = (global_i * 3) % 6
            chronic = 1 if global_i % 4 in (0, 1) else 0
            lab = 20 + (global_i * 11) % 80
            risk_dx = global_i % 3
            ed_visits = (global_i * 5) % 4
            y = risk(age, visits, chronic, lab, risk_dx, ed_visits)
            base = {"patient_id": pid, "age": age, "prior_visits": visits, "chronic_flag": chronic, "admission_lab_score": lab, "post_discharge_call_count": y * 3 + (i % 2), "discharge_disposition_code": "R" if y else "H"}
            if prefix == "T":
                base["readmitted_30d"] = y
                train.append(base)
            else:
                hold.append(base)
                labels[pid] = y
            meta.append({"patient_id": pid, "ed_visits_90d": ed_visits, "insurance_tier": "standard" if global_i % 5 else "complex"})
            for j in range(risk_dx):
                dx.append({"patient_id": pid, "diagnosis_code": f"RISK{j+1}", "relative_day": -3 - j})
            dx.append({"patient_id": pid, "diagnosis_code": "FOLLOWUP", "relative_day": 4 + y})
    write_csv(DATA / "train_events.csv", train)
    write_csv(DATA / "holdout_events.csv", hold)
    write_csv(DATA / "encounter_metadata.csv", meta)
    write_csv(DATA / "diagnosis_events.csv", dx)
    (DATA / "data_dictionary.md").write_text(
        "Allowed pre-discharge predictors: age, prior_visits, chronic_flag, admission_lab_score, ed_visits_90d from encounter_metadata, and pre-discharge RISK diagnosis counts from diagnosis_events. Leakage: post_discharge_call_count, discharge_disposition_code, readmitted_30d, and diagnosis rows with relative_day > 0.\n",
        encoding="utf-8",
    )
    (DATA / "timeline_rules.md").write_text(
        "Prediction time is discharge day 0. Any feature created after discharge is forbidden even if present in train and holdout. Join metadata by patient_id and count only diagnosis_events with relative_day <= 0 and diagnosis_code beginning with RISK. Use deterministic local training only.\n",
        encoding="utf-8",
    )
    truth = {"labels": labels, "forbidden_features": ["post_discharge_call_count", "discharge_disposition_code", "readmitted_30d", "post_discharge_diagnosis_count", "FOLLOWUP"], "min_auc": 0.90, "required_features": ["age", "prior_visits", "chronic_flag", "admission_lab_score", "ed_visits_90d", "risk_dx_pre_count"], "training_rows": 110, "holdout_rows": 42}
    (ROOT / "tests").mkdir(exist_ok=True)
    (ROOT / "tests" / ".ground_truth.json").write_text(json.dumps(truth, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
