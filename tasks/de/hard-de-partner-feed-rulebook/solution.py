from __future__ import annotations

import csv
import json
from pathlib import Path

from openpyxl import load_workbook

DATA = Path("../environment/data")


def main():
    wb = load_workbook(DATA / "historical_profile.xlsx", data_only=True)
    cat = {r[0]: r[1] for r in wb["Categories"].iter_rows(min_row=2, values_only=True)}
    bounds = {r[0]: (float(r[1]), float(r[2])) for r in wb["Profiles"].iter_rows(min_row=2, values_only=True)}
    units = {r[0]: float(r[1]) for r in wb["Units"].iter_rows(min_row=2, values_only=True)}
    overrides = {(r[0], r[1]): float(r[2]) for r in wb["PartnerOverrides"].iter_rows(min_row=2, values_only=True)}
    raw = list(csv.DictReader((DATA / "current_feed.csv").open(encoding="utf-8")))
    latest = {}
    duplicate = []
    for row in raw:
        key = (row["partner_id"], row["sku"])
        if key in latest:
            duplicate.append(f"{key[0]}:{key[1]}")
        if key not in latest or row["updated_at"] > latest[key]["updated_at"]:
            latest[key] = row
    out = []
    rejected = {"negative_quantity": [], "unknown_category": [], "unknown_unit": [], "duplicate_replaced": duplicate}
    override_applied = []
    for (partner, sku), row in sorted(latest.items()):
        category = cat.get(row["category"])
        if not category:
            rejected["unknown_category"].append(f"{partner}:{sku}")
            continue
        unit = row["unit"]
        if unit not in units:
            rejected["unknown_unit"].append(f"{partner}:{sku}")
            continue
        qty = float(row["quantity"]) * units[unit]
        if qty <= 0:
            rejected["negative_quantity"].append(f"{partner}:{sku}")
            continue
        lo, hi = bounds[category]
        if (partner, sku) in overrides:
            hi = overrides[(partner, sku)]
            override_applied.append(f"{partner}:{sku}")
        if not (lo <= qty <= hi):
            rejected.setdefault("out_of_bounds", []).append(f"{partner}:{sku}")
            continue
        out.append({"partner_id": partner, "sku": sku, "quantity_kg": round(qty, 5), "category": category, "lot_id": row["lot_id"]})
    with open("canonical_feed.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["partner_id", "sku", "quantity_kg", "category", "lot_id"])
        w.writeheader()
        w.writerows(out)
    rules = {"dedupe_key": ["partner_id", "sku"], "unit_conversions": units, "valid_categories": sorted(bounds), "positive_quantity": True, "bounds": {k: {"min": v[0], "max": v[1]} for k, v in bounds.items()}, "partner_overrides": [f"{p}:{s}" for p, s in overrides]}
    Path("quality_rules.json").write_text(json.dumps(rules, indent=2), encoding="utf-8")
    Path("quality_report.json").write_text(json.dumps({"accepted_count": len(out), "rejected": rejected, "override_applied": override_applied}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
