from __future__ import annotations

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
        return list(documents)
