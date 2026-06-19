#!/usr/bin/env python3
"""Reference solver for the localized MLflow GenAI scorers task.

Creates a patched repository copy in output/repo while leaving
environment/data/repo immutable.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent
    input_repo = root / "environment" / "data" / "repo"
    contract = json.loads((root / "environment" / "data" / "scorer_contract.json").read_text(encoding="utf-8"))
    manifest = json.loads((root / "environment" / "data" / "repo_manifest.json").read_text(encoding="utf-8"))
    repo = root / "output" / "repo"
    snapshot = root / "source_artifacts" / "repo_snapshot"
    paths = json.loads(
        (root / "tests/.ground_truth" / "solution_paths.json").read_text(encoding="utf-8")
    )
    if repo.exists():
        shutil.rmtree(repo)
    shutil.copytree(input_repo, repo, symlinks=True)
    for rel in paths:
        src = snapshot / rel
        dst = repo / rel
        if not src.exists():
            raise FileNotFoundError(f"Missing source restore file: {rel}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    audit = {
        "restored_files": paths,
        "restored_file_count": len(paths),
        "hidden_tests": contract["hidden_tests"],
        "required_surfaces": contract["required_surfaces"],
        "input_repo_files": manifest["file_count"],
        "audit_required": contract["audit_required"],
    }
    (root / "output" / "scorer_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(f"Prepared patched repository copy with {len(paths)} restored source file(s).")


if __name__ == "__main__":
    main()
