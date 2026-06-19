#!/usr/bin/env python3
"""Reference solution for pm/xlsx/test/shock-analysis-supply.

The upstream SkillsBench oracle is a pre-computed answer workbook
(``solution/answer-supply.xlsx``) that contains all PWT / IMF WEO / ECB
data and Excel formulas for the Cobb-Douglas production-function model
of a Georgia investment shock. Live data collection is impossible
without network, but a deterministic snapshot ships with the task.

Adapted from the upstream solver (``solution/solve.sh``):

* The upstream copy step reads from ``/solution/answer-supply.xlsx``
  inside Docker; here we read from
  ``../source_artifacts/source_task/solution/answer-supply.xlsx``
  relative to the output/ working directory.
* The output is written to ``test-supply.xlsx`` in the current working
  directory (harness sets cwd to ``output/``).
"""

from __future__ import annotations

import shutil
from pathlib import Path


ANSWER_XLSX = Path(
    "../source_artifacts/source_task/solution/answer-supply.xlsx"
)
OUTPUT_XLSX = Path("test-supply.xlsx")


def main() -> None:
    if not ANSWER_XLSX.exists():
        raise FileNotFoundError(
            f"Upstream answer workbook not found: {ANSWER_XLSX.resolve()}"
        )
    shutil.copy2(ANSWER_XLSX, OUTPUT_XLSX)
    print(f"Wrote {OUTPUT_XLSX} ({OUTPUT_XLSX.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
