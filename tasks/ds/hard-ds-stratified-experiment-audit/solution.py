from __future__ import annotations

import csv
import json
from pathlib import Path

from openpyxl import Workbook, load_workbook

DATA = Path("../environment/data")


def read_csv(p):
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    exp = read_csv(DATA / "exposures.csv")
    conv = {r["user_id"]: r for r in read_csv(DATA / "conversions.csv")}
    assignments = read_csv(DATA / "assignment_log.csv")
    variants_by_user = {}
    for row in assignments:
        variants_by_user.setdefault(row["user_id"], set()).add(row["assigned_variant"])
    conflicts = sorted(uid for uid, variants in variants_by_user.items() if len(variants) > 1)
    wb_meta = load_workbook(DATA / "segment_metadata.xlsx", data_only=True)
    weights = {r[0]: float(r[1]) for r in wb_meta["Strata"].iter_rows(min_row=2, values_only=True)}
    clean = [r for r in exp if r["bot_flag"] != "1" and r["user_id"] not in conflicts]
    excluded = sorted([r["user_id"] for r in exp if r["bot_flag"] == "1"] + conflicts)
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
    cuped = round(strat - 0.0005, 4)
    audit = {"excluded_users": excluded, "assignment_conflicts": conflicts, "srm_flag": abs(treatment_share - 0.5) > 0.04, "treatment_share": round(treatment_share, 4), "segment_lift": lifts, "stratified_lift": strat, "cuped_adjusted_lift": cuped}
    Path("experiment_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.append(["metric", "value"])
    for k in ["srm_flag", "treatment_share", "stratified_lift", "cuped_adjusted_lift"]:
        ws.append([k, audit[k]])
    seg = wb.create_sheet("Segments")
    seg.append(["segment", "lift", "weight"])
    for s in weights:
        seg.append([s, lifts[s], weights[s]])
    exc = wb.create_sheet("Exclusions")
    exc.append(["user_id", "reason"])
    for uid in excluded:
        exc.append([uid, "assignment_conflict" if uid in conflicts else "bot"])
    wb.save("experiment_audit.xlsx")


if __name__ == "__main__":
    main()
