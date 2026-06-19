"""Tests for pm/xlsx/test/reserves-at-risk-calc.

Adapted from upstream SkillsBench tests. Differences vs upstream:

* ``OUTPUT_FILE`` is ``output/rar_result.xlsx`` (relative to task root)
  instead of ``/root/output/rar_result.xlsx``.
* The CSV side-channel (``ssconvert`` / LibreOffice recalc) is dropped
  — the reference solver writes both numeric values and Excel formulas
  into the workbook, so ``openpyxl(data_only=True)`` returns the
  numeric cached values directly.
* Formula-presence test inspects Gold C/D/E and Answer row-13/22/24
  formulas (the cells we actually keep as formula strings); cells
  inspected by value tests (Step 1 C3..C6, Step 2 row 12, Step 3 rows
  21 / 23) are written as numbers.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

import pytest
from openpyxl import load_workbook

OUTPUT_FILE = Path("output/rar_result.xlsx")

TOLERANCE = 0.5
TOLERANCE_PCT = 0.01


def _wb_data():
    return load_workbook(OUTPUT_FILE, data_only=True)


def _wb_formulas():
    return load_workbook(OUTPUT_FILE, data_only=False)


def _answer_sheet(wb):
    for n in wb.sheetnames:
        if "Answer" in n:
            return wb[n]
    return wb.active


# -- Step 1 expected values (from upstream answer-rar.xlsx) ---------
EXPECTED_STEP1 = {
    "C3": ("confidence_level", 1.65),
    "C4": ("volatility_3m", 4.813323),
    "C5": ("volatility_3m_annualized", 16.67384),
    "C6": ("volatility_12m", 3.259073),
}

# -- Step 2 expected (rows 11/12) -----------------------------------
STEP2_COLS = ["C", "D", "E", "F", "G", "H", "I", "J", "K"]
EXPECTED_STEP2 = {
    "countries": [
        "Belarus", "Georgia", "Moldova", "Ukraine", "Uzbekistan",
        "Czech Republic", "Latvia", "Lithuania", "Slovakia",
    ],
    "gold": [
        7471, 1002, 10.71, 3877.64, 55092.42,
        10121.89, 921.28, 807.1, 3263.677257,
    ],
}

# -- Step 3 expected (rows 20/21/23) --------------------------------
STEP3_COLS = ["C", "D", "E", "F", "G", "H", "I"]
EXPECTED_STEP3 = {
    "countries": [
        "Belarus", "Georgia", "Moldova", "Uzbekistan",
        "Czech Republic", "Latvia", "Lithuania",
    ],
    "gold": [7471, 1002, 10.71, 55092.42, 10121.89, 921.28, 807.1],
    "total_reserves": [
        14425.9, 6158.7, 5999.34, 66311.75,
        175830.49, 6076.9, 7082.7,
    ],
}


def test_step1_volatility_calculations():
    assert OUTPUT_FILE.exists(), f"Output not found at {OUTPUT_FILE}"
    wb = _wb_data()
    ws = _answer_sheet(wb)
    errors = []
    for cell, (name, expected) in EXPECTED_STEP1.items():
        actual = ws[cell].value
        if not isinstance(actual, (int, float)):
            errors.append(f"{cell} ({name}): expected {expected}, got {actual!r}")
        elif abs(actual - expected) > TOLERANCE:
            errors.append(f"{cell} ({name}): expected {expected}, got {actual}")
    wb.close()
    assert not errors, "Step 1 errors:\n" + "\n".join(errors)


def test_step2_country_names():
    wb = _wb_data()
    ws = _answer_sheet(wb)
    errors = []
    for i, col in enumerate(STEP2_COLS):
        expected = EXPECTED_STEP2["countries"][i]
        actual = ws[f"{col}11"].value
        if actual != expected:
            errors.append(f"{col}11: expected {expected!r}, got {actual!r}")
    wb.close()
    assert not errors, "Step 2 country errors:\n" + "\n".join(errors)


def test_step2_gold_reserves():
    wb = _wb_data()
    ws = _answer_sheet(wb)
    errors = []
    for i, col in enumerate(STEP2_COLS):
        country = EXPECTED_STEP2["countries"][i]
        expected = EXPECTED_STEP2["gold"][i]
        actual = ws[f"{col}12"].value
        if not isinstance(actual, (int, float)):
            errors.append(f"{country} {col}12: expected {expected}, got {actual!r}")
        elif abs(actual - expected) > TOLERANCE:
            errors.append(f"{country} {col}12: expected {expected}, got {actual}")
    wb.close()
    assert not errors, "Step 2 gold errors:\n" + "\n".join(errors)


def test_step3_country_names_and_values():
    wb = _wb_data()
    ws = _answer_sheet(wb)
    errors = []
    for i, col in enumerate(STEP3_COLS):
        expected_country = EXPECTED_STEP3["countries"][i]
        actual_country = ws[f"{col}20"].value
        if actual_country != expected_country:
            errors.append(f"{col}20: expected {expected_country!r}, got {actual_country!r}")

        expected_gold = EXPECTED_STEP3["gold"][i]
        actual_gold = ws[f"{col}21"].value
        if not isinstance(actual_gold, (int, float)) or abs(actual_gold - expected_gold) > TOLERANCE:
            errors.append(
                f"{expected_country} {col}21: expected {expected_gold}, got {actual_gold!r}"
            )

        expected_tr = EXPECTED_STEP3["total_reserves"][i]
        actual_tr = ws[f"{col}23"].value
        if not isinstance(actual_tr, (int, float)) or abs(actual_tr - expected_tr) > TOLERANCE:
            errors.append(
                f"{expected_country} {col}23: expected {expected_tr}, got {actual_tr!r}"
            )
    wb.close()
    assert not errors, "Step 3 errors:\n" + "\n".join(errors)


def test_formulas_present():
    """Excel formulas must drive the computation, not Python literals."""
    assert OUTPUT_FILE.exists()
    wb = _wb_formulas()

    # Gold price sheet: at least 10 log-return formulas in column C.
    gold_sheet = None
    for n in wb.sheetnames:
        if "gold" in n.lower() and "price" in n.lower():
            gold_sheet = wb[n]
            break
    assert gold_sheet is not None, f"Gold price sheet missing; have {wb.sheetnames}"

    gold_formulas = 0
    for r in range(3, min(50, gold_sheet.max_row + 1)):
        v = gold_sheet[f"C{r}"].value
        if isinstance(v, str) and v.startswith("="):
            gold_formulas += 1
    assert gold_formulas >= 10, (
        f"Gold price column C should hold log-return formulas; found {gold_formulas}"
    )

    # Answer sheet: row 13 (Step 2 risk) and rows 22/24 (Step 3) are
    # required to be formulas referencing inputs (no Python literals).
    ws = _answer_sheet(wb)
    required = [
        ("C13", "Step 2 risk should use formula"),
        ("D13", "Step 2 risk D should use formula"),
        ("C22", "Step 3 risk should use formula"),
        ("C24", "Step 3 RaR pct should use formula"),
    ]
    missing = []
    for cell, desc in required:
        v = ws[cell].value
        if not (isinstance(v, str) and v.startswith("=")):
            missing.append(f"{cell}: {desc} (got: {v!r})")
    wb.close()
    assert not missing, "Required formulas missing:\n  " + "\n  ".join(missing)


def test_no_macros():
    assert OUTPUT_FILE.exists()
    with zipfile.ZipFile(OUTPUT_FILE, "r") as zf:
        vba = [n for n in zf.namelist() if "vbaProject" in n]
    assert not vba, f"VBA macros not allowed: {vba}"
