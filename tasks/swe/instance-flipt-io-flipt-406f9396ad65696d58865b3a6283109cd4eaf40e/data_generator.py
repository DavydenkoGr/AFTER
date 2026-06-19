#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
src = ROOT / "source_artifacts" / "distilled_fixture" / "repo"
dst = ROOT / "environment" / "data" / "repo"

(ROOT / "environment" / "data").mkdir(parents=True, exist_ok=True)

if not src.exists():
    raise FileNotFoundError(f"Missing distilled fixture: {src}")
if dst.exists():
    shutil.rmtree(dst)
shutil.copytree(src, dst)
(ROOT / "environment" / "data" / "repo_manifest.json").write_text(
    json.dumps(
        {
            "source": "distilled_fixture",
            "file_count": sum(1 for path in dst.rglob("*") if path.is_file()),
        },
        indent=2,
    ),
    encoding="utf-8",
)
(ROOT / "environment" / "skills").mkdir(parents=True, exist_ok=True)
for rel in ["validation_result.json"]:
    path = ROOT / rel
    if path.exists():
        path.unlink()
print(f"Prepared distilled runtime-config fixture with {sum(1 for path in dst.rglob('*') if path.is_file())} files.")
