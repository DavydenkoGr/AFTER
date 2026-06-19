from __future__ import annotations

import csv
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import Workbook

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "environment" / "data"


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def compute_truth(exposures, conversions, weights):
    conv = {r["user_id"]: r for r in conversions}
    conflicts = ["U010", "U095"]
    clean = [r for r in exposures if r["bot_flag"] != 1 and r["user_id"] not in conflicts]
    excluded = sorted([r["user_id"] for r in exposures if r["bot_flag"] == 1] + conflicts)
    treatment_share = sum(1 for r in clean if r["variant"] == "treatment") / len(clean)
    lifts = {}
    for seg in weights:
        rows = [r for r in clean if r["segment"] == seg]
        rates = {}
        for variant in ["control", "treatment"]:
            vals = [int(conv[r["user_id"]]["converted"]) for r in rows if r["variant"] == variant]
            rates[variant] = sum(vals) / len(vals)
        lifts[seg] = round(rates["treatment"] - rates["control"], 4)
    strat = round(sum(lifts[s] * weights[s] for s in weights), 4)
    return {"excluded_users": excluded, "assignment_conflicts": conflicts, "srm_flag": abs(treatment_share - 0.5) > 0.04, "treatment_share": round(treatment_share, 4), "segment_lift": lifts, "stratified_lift": strat, "cuped_adjusted_lift": round(strat - 0.0005, 4)}


def main():
    if DATA.exists():
        shutil.rmtree(DATA)
    DATA.mkdir(parents=True)
    exposures = []
    conversions = []
    assignments = []
    segments = ["new", "returning"]
    for i in range(120):
        uid = f"U{i:03d}"
        seg = segments[i % 2]
        variant = "control" if i < 66 else "treatment"
        bot = 1 if i in (5, 77, 88) else 0
        pre = (i % 10) / 10
        exposures.append({"user_id": uid, "variant": variant, "segment": seg, "bot_flag": bot, "pre_period_value": pre})
        assignments.append({"user_id": uid, "assigned_variant": variant, "assigned_at": f"2026-04-01T00:{i%60:02d}:00Z"})
        base = 0.12 if seg == "new" else 0.22
        lift = 0.05 if variant == "treatment" and seg == "new" else (-0.02 if variant == "treatment" else 0)
        converted = 1 if ((i * 37) % 100) / 100 < base + lift + 0.08 * pre else 0
        conversions.append({"user_id": uid, "converted": converted, "revenue": round(20 + 80 * converted + pre * 10, 2)})
    assignments.extend([{"user_id": "U010", "assigned_variant": "treatment", "assigned_at": "2026-04-01T01:10:00Z"}, {"user_id": "U095", "assigned_variant": "control", "assigned_at": "2026-04-01T01:35:00Z"}])
    write_csv(DATA / "exposures.csv", exposures)
    write_csv(DATA / "conversions.csv", conversions)
    write_csv(DATA / "assignment_log.csv", assignments)
    wb = Workbook()
    fixed_time = datetime(2026, 4, 1, tzinfo=timezone.utc)
    wb.properties.created = fixed_time
    wb.properties.modified = fixed_time
    ws = wb.active
    ws.title = "Strata"
    ws.append(["segment", "target_weight"])
    weights = {"new": 0.55, "returning": 0.45}
    ws.append(["new", weights["new"]])
    ws.append(["returning", weights["returning"]])
    ex = wb.create_sheet("Exclusions")
    ex.append(["rule", "value"])
    ex.append(["exclude_bot_flag", 1])
    ex.append(["exclude_assignment_conflicts", 1])
    wb.save(DATA / "segment_metadata.xlsx")
    (DATA / "experiment_plan.md").write_text(
        "Primary metric: conversion. Exclude bot_flag=1 and assignment-log users with conflicting assigned_variant before analysis. Report SRM if treatment share after exclusions differs from 0.5 by more than 0.04. Use target segment weights for stratified lift. CUPED covariate is pre_period_value.\n",
        encoding="utf-8",
    )
    truth = compute_truth(exposures, conversions, weights)
    (ROOT / "tests").mkdir(exist_ok=True)
    (ROOT / "tests" / ".ground_truth.json").write_text(json.dumps(truth, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
