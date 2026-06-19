#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HIDDEN_TESTS = ['tests/cli/test_scorers.py']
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

# Stash a copy of the CLI test under environment/data/cli_tests/ so the solver
# can read it as a visible contract before deleting it from the working repo.
cli_test_src = ROOT / "source_artifacts" / "repo_snapshot" / "tests" / "cli" / "test_scorers.py"
cli_test_dst_dir = ROOT / "environment" / "data" / "cli_tests"
cli_test_dst_dir.mkdir(parents=True, exist_ok=True)
if cli_test_src.exists():
    shutil.copy2(cli_test_src, cli_test_dst_dir / "test_scorers.py")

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
(ROOT / "environment" / "data" / "scorer_contract.json").write_text(
    json.dumps(
        {
            "hidden_tests": HIDDEN_TESTS,
            "visible_cli_test_fixture": "environment/data/cli_tests/test_scorers.py",
            "required_surfaces": [
                "mlflow.genai.scorers",
                "mlflow.genai.judges.make_judge",
                "mlflow cli scorers",
                "sqlite tracking store",
            ],
            "audit_required": True,
            "audit_schema": {
                "restored_files": "list[string] of repo-relative paths the solver re-wrote",
                "restored_file_count": "int (>= 10)",
                "hidden_tests": "list[string], must equal scorer_contract.hidden_tests",
                "required_surfaces": "list[string], must include scorer_contract.required_surfaces",
                "input_repo_files": "int copied from repo_manifest.file_count",
                "audit_required": "bool copied from scorer_contract.audit_required",
            },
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
