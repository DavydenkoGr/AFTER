#!/usr/bin/env python3
"""Reference solver for haystack#3837 distilled fixture.

Patches output/repo/preprocessor.py so PreProcessor.process emits
an actionable warning when a processed document exceeds the configured
max_chars_check threshold.
"""
from __future__ import annotations

import shutil
from pathlib import Path

INPUT_REPO = Path("..") / "environment" / "data" / "repo"
REPO = Path("repo")
TARGET = REPO / "preprocessor.py"

FIXED_SOURCE = '''from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class Document:
    def __init__(self, content: str, id: str):
        self.content = content
        self.id = id


class PreProcessor:
    def __init__(self, max_chars_check: int = 10_000):
        self.max_chars_check = max_chars_check

    def process(self, documents: list[Document]) -> list[Document]:
        processed = list(documents)
        self._warn_on_long_documents(processed)
        return processed

    def _warn_on_long_documents(self, documents: list[Document]) -> None:
        for document in documents:
            length = len(document.content)
            if length > self.max_chars_check:
                logger.warning(
                    "Document %s is %s characters long after preprocessing, "
                    "where the maximum length should be %s. "
                    "Something might be wrong with the splitting, check the "
                    "document affected to prevent issues at query time.",
                    document.id,
                    length,
                    self.max_chars_check,
                )
'''


def main() -> None:
    if not INPUT_REPO.exists():
        raise FileNotFoundError(f"Missing repo fixture at {INPUT_REPO.resolve()}")
    if REPO.exists():
        shutil.rmtree(REPO)
    shutil.copytree(INPUT_REPO, REPO)
    TARGET.write_text(FIXED_SOURCE, encoding="utf-8")
    print(f"Patched {TARGET}")


if __name__ == "__main__":
    main()
