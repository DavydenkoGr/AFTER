#!/usr/bin/env python3
from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = [
    ('source_artifacts/source_tree/environment/income.xlsx', 'environment/data/income.xlsx'),
    ('source_artifacts/source_tree/environment/population.pdf', 'environment/data/population.pdf')
]
CLEANUPS = ['output/demographic_analysis.xlsx']

for rel in CLEANUPS:
    target = ROOT / rel
    if target.is_dir():
        shutil.rmtree(target)
    elif target.exists():
        target.unlink()

(ROOT / "environment" / "data").mkdir(parents=True, exist_ok=True)

for src_rel, dst_rel in FILES:
    src = ROOT / src_rel
    dst = ROOT / dst_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

(ROOT / "environment" / "skills").mkdir(parents=True, exist_ok=True)
print(f"Prepared {len(FILES)} localized input file(s).")
