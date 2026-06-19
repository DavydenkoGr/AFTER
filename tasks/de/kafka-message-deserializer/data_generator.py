#!/usr/bin/env python3
"""No-op data generator for self-generating tasks.

The reference solution at solution.py creates any inputs it needs at
runtime; environment/data/ has nothing to pre-populate. This script
exists because validate_task.sh requires every task to ship
a data_generator.py and a non-empty environment/data/. We satisfy both
by writing a single sentinel marker file.
"""

from pathlib import Path

if __name__ == "__main__":
    data_dir = Path("environment/data")
    data_dir.mkdir(parents=True, exist_ok=True)
    marker = data_dir / "_self_generating.md"
    if not marker.exists():
        marker.write_text(
            "# Self-generating task\n\n"
            "This task's `solution.py` creates its own inputs at runtime.\n"
            "`environment/data/` carries only this sentinel so \n"
            "validate_task.sh stage 2 reports a non-empty data dir.\n"
        )
