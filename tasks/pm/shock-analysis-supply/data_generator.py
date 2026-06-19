#!/usr/bin/env python3
"""Copy SkillsBench upstream inputs into environment/data/."""
from __future__ import annotations
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE_INPUTS = ROOT / "source_artifacts" / "source_task" / "inputs"
DATA_DIR = ROOT / "environment" / "data"


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for item in DATA_DIR.iterdir():
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()
    if not SOURCE_INPUTS.exists():
        (DATA_DIR / "README.md").write_text(
            "This task has no external input files.\n"
        )
        return
    for item in sorted(SOURCE_INPUTS.iterdir()):
        if item.name == ".DS_Store":
            continue
        dst = DATA_DIR / item.name
        if item.is_dir():
            shutil.copytree(item, dst)
        else:
            shutil.copy2(item, dst)


if __name__ == "__main__":
    main()
