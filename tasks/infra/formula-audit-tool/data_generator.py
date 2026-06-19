#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

import json
from pathlib import Path
from openpyxl import Workbook

# Create environment/data directory
data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

# Create a sample workbook with various formulas
wb = Workbook()
ws1 = wb.active
ws1.title = 'Sheet1'

# Add some test data and formulas
ws1['A1'] = 10
ws1['B1'] = 20
ws1['C1'] = '=A1+B1'  # Relative references
ws1['D1'] = '=$A$1*$B$1'  # Absolute references
ws1['E1'] = '=A1*2'  # Relative with constant

ws1['A2'] = 5
ws1['B2'] = 3
ws1['C2'] = '=A2+B2'  # Relative references
ws1['D2'] = '=$A$1+$B$1'  # Absolute references (wrong for spec)
ws1['E2'] = '=SUM(A1:B1)'  # Range formula

# Add a second sheet
ws2 = wb.create_sheet('Sheet2')
ws2['A1'] = 100
ws2['B1'] = 50
ws2['C1'] = '=A1-B1'  # Relative references
ws2['D1'] = '=$A$1/$B$1'  # Absolute references
ws2['E1'] = '=A1'  # Simple reference

# Save workbook
wb.save(data_dir / 'audit.xlsx')
print(f"Created {data_dir / 'audit.xlsx'}")

# Create specification file
spec = {
    "specs": [
        {
            "sheet": "Sheet1",
            "cell": "C1",
            "expected_pattern": "=A1\\+B1"
        },
        {
            "sheet": "Sheet1",
            "cell": "D1",
            "expected_pattern": "=\\$A\\$1\\*\\$B\\$1"
        },
        {
            "sheet": "Sheet1",
            "cell": "E1",
            "expected_pattern": "=A1\\*2"
        },
        {
            "sheet": "Sheet1",
            "cell": "C2",
            "expected_pattern": "=A2\\+B2"
        },
        {
            "sheet": "Sheet1",
            "cell": "D2",
            "expected_pattern": "=\\$A\\$1\\*\\$B\\$1"
        },
        {
            "sheet": "Sheet1",
            "cell": "E2",
            "expected_pattern": "=SUM\\(A1:B1\\)"
        },
        {
            "sheet": "Sheet2",
            "cell": "C1",
            "expected_pattern": "=A1\\-B1"
        },
        {
            "sheet": "Sheet2",
            "cell": "D1",
            "expected_pattern": "=\\$A\\$1/\\$B\\$1"
        },
        {
            "sheet": "Sheet2",
            "cell": "E1",
            "expected_pattern": "=A1"
        },
        {
            "sheet": "Sheet1",
            "cell": "F1",
            "expected_pattern": "=A1\\+B1"
        }
    ]
}

with open(data_dir / 'spec.json', 'w') as f:
    json.dump(spec, f, indent=2)
print(f"Created {data_dir / 'spec.json'}")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
