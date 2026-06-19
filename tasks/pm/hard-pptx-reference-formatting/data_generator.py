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

    (DATA_DIR / "format_contract.json").write_text(
        json.dumps(
            {
                "font_family": "Arial",
                "font_size_pt": 16,
                "font_color": "989596",
                "bold": False,
                "reference_slide_title": "Reference",
                "audit_required": True,
                "title_detection": {
                    "description": (
                        "A 'dangling paper title' is a text-box paragraph on a content "
                        "slide that reads like an academic paper title: 4-20 alpha words, "
                        "15-160 chars after whitespace collapse, mostly title-case "
                        "(>= 60% words start uppercase, or >= 50% with a colon/dash), "
                        "and not a URL/DOI/year. It typically sits as a small caption "
                        "rather than the slide's main heading."
                    ),
                    "min_chars": 15,
                    "max_chars": 160,
                    "min_words": 4,
                    "max_words": 20,
                    "title_case_ratio": 0.60,
                    "title_case_ratio_with_colon_or_dash": 0.50,
                    "excluded_tokens": ["http://", "https://", "www.", "doi", "arxiv"],
                    "excluded_pattern_year": "\\b(19|20)\\d{2}\\b",
                    "quoted_text_strong_signal": True
                },
                "dedupe": {
                    "rule": "Normalize each title by collapsing all runs of whitespace into single spaces, then drop later duplicates. Preserve first-seen order across slides.",
                    "expected_unique_count": 4
                },
                "positioning": {
                    "rule": "After styling, place each dangling-title shape at the bottom of its slide. The shape's top-left y (EMU) must be >= 0.80 * slide_height; the box should span the full slide width and be centered horizontally.",
                    "bottom_y_fraction_min": 0.80
                },
                "reference_slide": {
                    "placement": "Append as the final slide. Title text is the value of 'reference_slide_title'. Body lists each unique paper title as an auto-numbered bullet (arabicPeriod), in first-seen order, no duplicates.",
                    "layout_hint": "Use a standard title+content layout (e.g. slideLayout2.xml)."
                }
            },
            indent=2,
        ),
        encoding="utf-8",
    )



if __name__ == "__main__":
    main()
