#!/usr/bin/env python3
"""Inspect violations.json and print a summary table.

Usage:
    python3 scripts/inspect_violations.py [VIOLATIONS_PATH]

Defaults to ./violations.json
"""
import json
import sys
from collections import Counter
from pathlib import Path


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("violations.json")
    if not path.exists():
        print(f"ERROR: {path} not found.")
        sys.exit(1)

    with open(path) as f:
        violations = json.load(f)

    print(f"Total violations: {len(violations)}")
    print(f"Unique rows violated: {len(set(v['row_index'] for v in violations))}")
    print()

    # By column
    by_col = Counter(v["column"] for v in violations)
    print("Violations by column:")
    print(f"  {'Column':25s} {'Count':>6s}")
    print(f"  {'-' * 25} {'-' * 6}")
    for col, count in by_col.most_common():
        print(f"  {col:25s} {count:6d}")
    print()

    # By check type
    by_check = Counter(v["check"] for v in violations)
    print("Violations by check:")
    print(f"  {'Check':40s} {'Count':>6s}")
    print(f"  {'-' * 40} {'-' * 6}")
    for check, count in by_check.most_common():
        print(f"  {check:40s} {count:6d}")
    print()

    # Sample violations
    print("Sample violations (first 5):")
    for v in violations[:5]:
        print(f"  Row {v['row_index']}: {v['column']} / {v['check']} = {v['value']}")


if __name__ == "__main__":
    main()
