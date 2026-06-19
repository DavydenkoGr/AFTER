#!/usr/bin/env python3
from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
src = ROOT / "source_artifacts" / "source_tree" / "environment" / "task_file"
dst = ROOT / "environment" / "data" / "task_file"
if dst.exists():
    shutil.rmtree(dst)
dst.parent.mkdir(parents=True, exist_ok=True)
shutil.copytree(src, dst)
# Output directory is <task>/output/output_data/ (cwd=output/, bare-name write
# in solution.py). Do not pre-create output_data/ at task root.
stray = ROOT / "output_data"
if stray.exists():
    shutil.rmtree(stray)
out = ROOT / "output" / "output_data"
out.mkdir(parents=True, exist_ok=True)
(ROOT / "environment" / "skills").mkdir(parents=True, exist_ok=True)
print("Prepared task_file input data.")
