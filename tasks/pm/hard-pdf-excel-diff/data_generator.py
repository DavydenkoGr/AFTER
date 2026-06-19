#!/usr/bin/env python3
"""Prepare visible input data for the localized PM task."""

from __future__ import annotations

import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE_INPUTS = ROOT / "source_artifacts" / "source_task" / "inputs"
DATA_DIR = ROOT / "environment" / "data"


def copy_item(src: Path, dest: Path) -> None:
    if dest.exists():
        if dest.is_dir():
            shutil.rmtree(dest)
        else:
            dest.unlink()
    if src.is_dir():
        shutil.copytree(src, dest)
    else:
        shutil.copy2(src, dest)


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for item in DATA_DIR.iterdir():
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()

    copied = []
    if SOURCE_INPUTS.exists():
        for item in sorted(SOURCE_INPUTS.iterdir()):
            if item.name == ".DS_Store":
                continue
            copy_item(item, DATA_DIR / item.name)
            copied.append(item.name)

    if not copied:
        marker = DATA_DIR / "README.md"
        marker.write_text(
            "This task has no external input files; create the requested artifacts in the workspace.\n",
            encoding="utf-8",
        )
        copied.append(marker.name)

    (DATA_DIR / "field_contract.json").write_text(
        json.dumps(
            {
                "id_field": "ID",
                "numeric_fields": ["Salary", "Years", "Score"],
                "text_fields": ["First", "Last", "Dept", "Position", "Location"],
                "sort_keys": ["id", "field"],
                "audit_required": True,
            },
            indent=2,
        ),
        encoding="utf-8",
    )



if __name__ == "__main__":
    main()
