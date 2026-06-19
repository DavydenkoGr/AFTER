#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HIDDEN_TESTS = ['tests/models/test_dependencies_schema.py']
src = ROOT / "source_artifacts" / "repo_snapshot"
dst = ROOT / "environment" / "data" / "repo"

(ROOT / "environment" / "data").mkdir(parents=True, exist_ok=True)

if not src.exists():
    raise FileNotFoundError(f"Missing source snapshot: {src}")
if dst.exists():
    shutil.rmtree(dst)
shutil.copytree(src, dst, symlinks=True)


def apply_patch(patch_path: Path) -> None:
    proc = subprocess.run(
        ["patch", "-p1"],
        cwd=dst,
        input=patch_path.read_text(encoding="utf-8"),
        text=True,
        capture_output=True,
        timeout=120,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Cannot apply {patch_path.name}:\n{proc.stdout}\n{proc.stderr}")


apply_patch(ROOT / "source_artifacts" / "patch.diff")
for rel in HIDDEN_TESTS:
    target = dst / rel
    if target.exists():
        target.unlink()
(ROOT / "environment" / "data" / "repo_manifest.json").write_text(
    json.dumps(
        {
            "source": "repo_snapshot",
            "mutation": "patch.diff + hidden test removal",
            "file_count": sum(1 for path in dst.rglob("*") if path.is_file()),
        },
        indent=2,
    ),
    encoding="utf-8",
)
(ROOT / "environment" / "skills").mkdir(parents=True, exist_ok=True)
for rel in ["validation_result.json", "validation_mlflow.sqlite"]:
    path = ROOT / rel
    if path.exists():
        path.unlink()
print(f"Prepared FeatureBench mutated repository with {sum(1 for path in dst.rglob('*') if path.is_file())} files.")
