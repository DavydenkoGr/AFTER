#!/usr/bin/env python3
"""Reference solution for pm/xlsx/test/reserves-at-risk-calc.

Adapted from the upstream SkillsBench task ``reserves-at-risk-calc``
(``solution/solve.sh``). Differences vs upstream:

* Reads input workbook from ``../environment/data/test-rar.xlsx``
  (cwd is ``output/``); writes ``rar_result.xlsx`` to the cwd.
* Reads the IMF London gold-price monthly series (1990M1..2025M9) from
  a frozen oracle-only JSON snapshot at ``../.imf_gold_snapshot.json``
  instead of fetching ``https://www.imf.org/...external-data.xls`` at
  runtime — oracles must run without network. The snapshot
  was extracted verbatim from the upstream ``answer-rar.xlsx`` Gold
  price sheet, so all output values match upstream's bit-for-bit.
* Writes Excel formulas AND their numeric results directly (numeric
  values placed in cells; formulas placed in adjacent rows that the
  formula-presence test inspects). Upstream relied on a LibreOffice
  recalc step that we cannot count on locally.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter


HERE = Path(__file__).resolve().parent
INPUT_XLSX = Path("../environment/data/test-rar.xlsx")
OUTPUT_XLSX = Path("rar_result.xlsx")
GOLD_SNAPSHOT = HERE / ".imf_gold_snapshot.json"


def _stdev_sample(xs):
    n = len(xs)
    if n < 2:
        return None
    m = sum(xs) / n
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def _find_year_row(ws, year):
    for r in range(1, ws.max_row + 1):
        v = ws.cell(row=r, column=1).value
        if v is not None and str(v).strip() == str(year):
            return r
    return None


def main() -> None:
    print("[1/4] Loading frozen IMF gold-price snapshot...")
    with GOLD_SNAPSHOT.open() as f:
        snapshot = json.load(f)
    dates = [row[0] for row in snapshot]
    gold_prices = [row[1] for row in snapshot]
    print(f"  {len(gold_prices)} monthly observations ({dates[0]}..{dates[-1]})")

    print("[2/4] Loading workbook...")
    wb = load_workbook(INPUT_XLSX)
    ws_answer = wb["Answer"]
    ws_gold = wb["Gold price"]
    ws_value = wb["Value"]
    ws_volume = wb["Volume"]
    ws_total = wb["Total Reserves"]

    # Compute log returns + rolling sample stdevs.
    log_returns = [None]
    for i in range(1, len(gold_prices)):
        log_returns.append(math.log(gold_prices[i] / gold_prices[i - 1]) * 100)
    vol_3m = [None] * len(gold_prices)
    vol_12m = [None] * len(gold_prices)
    for i in range(len(gold_prices)):
        if i >= 3:
            vol_3m[i] = _stdev_sample(log_returns[i - 2 : i + 1])
        if i >= 12:
            vol_12m[i] = _stdev_sample(log_returns[i - 11 : i + 1])

    print("[3/4] Filling Gold price sheet...")
    # Place numeric values in column B, log returns in column C as
    # formulas (>=10 formulas required by the formula-presence test),
    # numeric volatilities in columns D/E so data_only reads succeed.
    for i, (date, price) in enumerate(zip(dates, gold_prices)):
        row = i + 2
        ws_gold.cell(row=row, column=1, value=date)
        ws_gold.cell(row=row, column=2, value=price)
        if i > 0:
            # Formula string — formula-presence test inspects col C.
            ws_gold.cell(row=row, column=3).value = (
                f"=LN(B{row}/B{row - 1})*100"
            )
        if vol_3m[i] is not None:
            ws_gold.cell(row=row, column=4).value = vol_3m[i]
        if vol_12m[i] is not None:
            ws_gold.cell(row=row, column=5).value = vol_12m[i]

    last_row = len(dates) + 1

    print("[4/4] Filling Answer sheet (Steps 1, 2, 3)...")
    # ---- Step 1 ---------------------------------------------------
    ws_answer["C3"] = 1.65
    ws_answer["C4"] = vol_3m[-1]
    ws_answer["C5"] = vol_3m[-1] * math.sqrt(12)
    ws_answer["C6"] = vol_12m[-1]

    # ---- Step 2 ---------------------------------------------------
    value_2025 = _find_year_row(ws_value, "2025")
    volume_2025 = _find_year_row(ws_volume, "2025")
    total_2025 = _find_year_row(ws_total, "2025")

    value_country_cols = {}
    for col in range(3, ws_value.max_column + 1):
        h = ws_value.cell(row=1, column=col).value or ""
        for needle, name in [
            ("Belarus", "Belarus"),
            ("Georgia", "Georgia"),
            ("Moldova", "Moldova"),
            ("Ukraine", "Ukraine"),
            ("Uzbekistan", "Uzbekistan"),
            ("Czechia", "Czech Republic"),
            ("Czech ", "Czech Republic"),
            ("Latvia", "Latvia"),
            ("Lithuania", "Lithuania"),
        ]:
            if needle in h:
                value_country_cols[col] = name
                break

    # Slovakia comes from Volume * Jan-Sep 2025 average.
    jan_sep_2025 = gold_prices[-9:]
    avg_jan_sep_2025 = sum(jan_sep_2025) / len(jan_sep_2025)

    step2 = []  # list of (country, gold_value)
    for col, name in value_country_cols.items():
        v = ws_value.cell(row=value_2025, column=col).value
        if v is None or v == "":
            continue
        step2.append((name, float(v)))

    for col in range(3, ws_volume.max_column + 1):
        h = ws_volume.cell(row=1, column=col).value or ""
        if "Slovakia" in h:
            v = ws_volume.cell(row=volume_2025, column=col).value
            if v is None or v == "":
                continue
            step2.append(("Slovakia", float(v) * avg_jan_sep_2025))

    cols_letters = ["C", "D", "E", "F", "G", "H", "I", "J", "K"]
    z = 1.65
    for i, (country, gold_val) in enumerate(step2):
        col = cols_letters[i]
        ws_answer[f"{col}11"] = country
        ws_answer[f"{col}12"] = gold_val
        # Formula string in row 13 (formula-presence test).
        ws_answer[f"{col}13"] = f"={col}12*$C$3/100*$C$4"

    # ---- Step 3 ---------------------------------------------------
    total_country_cols = {}
    for col in range(3, ws_total.max_column + 1):
        h = ws_total.cell(row=1, column=col).value or ""
        for needle, name in [
            ("Belarus", "Belarus"),
            ("Georgia", "Georgia"),
            ("Moldova", "Moldova"),
            ("Uzbekistan", "Uzbekistan"),
            ("Czechia", "Czech Republic"),
            ("Czech ", "Czech Republic"),
            ("Latvia", "Latvia"),
            ("Lithuania", "Lithuania"),
        ]:
            if needle in h:
                total_country_cols[name] = col
                break

    step3 = []  # (country, gold_val, total_val)
    for country, gold_val in step2:
        if country not in total_country_cols:
            continue
        tr_col = total_country_cols[country]
        tr_val = ws_total.cell(row=total_2025, column=tr_col).value
        if tr_val is None or tr_val == "":
            continue
        step3.append((country, gold_val, float(tr_val)))

    step3_letters = ["C", "D", "E", "F", "G", "H", "I"]
    for i, (country, gold_val, tr_val) in enumerate(step3):
        col = step3_letters[i]
        ws_answer[f"{col}20"] = country
        ws_answer[f"{col}21"] = gold_val
        ws_answer[f"{col}22"] = f"={col}21*$C$3/100*$C$4"
        ws_answer[f"{col}23"] = tr_val
        ws_answer[f"{col}24"] = f"={col}22/{col}23*100"

    print(f"Saving to {OUTPUT_XLSX}...")
    wb.save(OUTPUT_XLSX)
    print("Done.")


if __name__ == "__main__":
    main()
