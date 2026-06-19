from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

from openpyxl import Workbook

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "environment" / "data"


def main():
    if DATA.exists():
        shutil.rmtree(DATA)
    DATA.mkdir(parents=True)
    rows = [
        ["partner_id", "sku", "quantity", "unit", "category", "updated_at", "lot_id"],
        ["P1", "SKU-1", "1000", "g", "beverage", "2026-05-10", "L1"],
        ["P1", "SKU-1", "1.2", "kg", "beverages", "2026-05-11", "L1"],
        ["P2", "SKU-2", "5", "lb", "snack", "2026-05-10", "L2"],
        ["P3", "SKU-3", "-7", "kg", "produce", "2026-05-10", "L3"],
        ["P4", "SKU-4", "3", "kg", "unknown", "2026-05-10", "L4"],
        ["P5", "SKU-5", "250", "g", "snacks", "2026-05-10", "L5"],
        ["P6", "SKU-6", "48", "oz", "beverages", "2026-05-10", "L6"],
        ["P7", "SKU-7", "9", "box", "snack", "2026-05-10", "L7"],
        ["P8", "SKU-8", "4.5", "kg", "snack", "2026-05-10", "L8"],
    ]
    with (DATA / "current_feed.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    wb = Workbook()
    ws = wb.active
    ws.title = "Categories"
    ws.append(["raw", "canonical"])
    for row in [("beverage", "beverage"), ("beverages", "beverage"), ("snack", "snack"), ("snacks", "snack"), ("produce", "produce")]:
        ws.append(row)
    prof = wb.create_sheet("Profiles")
    prof.append(["canonical_category", "min_qty_kg", "max_qty_kg"])
    for row in [("beverage", 0.5, 2.0), ("snack", 0.1, 3.0), ("produce", 0.2, 10.0)]:
        prof.append(row)
    units = wb.create_sheet("Units")
    units.append(["unit", "kg_factor"])
    for row in [("g", 0.001), ("kg", 1.0), ("lb", 0.453592), ("oz", 0.0283495)]:
        units.append(row)
    overrides = wb.create_sheet("PartnerOverrides")
    overrides.append(["partner_id", "sku", "max_qty_kg"])
    overrides.append(["P8", "SKU-8", 5.0])
    wb.save(DATA / "historical_profile.xlsx")
    (DATA / "feed_contract.md").write_text(
        "Use latest row per partner_id + sku. Convert units using the workbook Units tab. Quantity must be positive and within historical category bounds unless PartnerOverrides provides a SKU-specific max. Unknown categories or units are rejected. Keep lot_id in the canonical output.\n",
        encoding="utf-8",
    )
    truth = {
        "canonical_rows": [
            {"partner_id": "P1", "sku": "SKU-1", "quantity_kg": 1.2, "category": "beverage", "lot_id": "L1"},
            {"partner_id": "P2", "sku": "SKU-2", "quantity_kg": 2.26796, "category": "snack", "lot_id": "L2"},
            {"partner_id": "P5", "sku": "SKU-5", "quantity_kg": 0.25, "category": "snack", "lot_id": "L5"},
            {"partner_id": "P6", "sku": "SKU-6", "quantity_kg": 1.36078, "category": "beverage", "lot_id": "L6"},
            {"partner_id": "P8", "sku": "SKU-8", "quantity_kg": 4.5, "category": "snack", "lot_id": "L8"},
        ],
        "rejected": {"negative_quantity": ["P3:SKU-3"], "unknown_category": ["P4:SKU-4"], "unknown_unit": ["P7:SKU-7"], "duplicate_replaced": ["P1:SKU-1"]},
        "override_applied": ["P8:SKU-8"],
    }
    (ROOT / "tests").mkdir(exist_ok=True)
    (ROOT / "tests" / ".ground_truth.json").write_text(json.dumps(truth, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
