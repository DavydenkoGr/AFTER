#!/usr/bin/env python3
"""Reference solver: write fixed batch_embedding.py into output/repo/.

Cwd at execution: <task>/output/. The repo fixture is at
../environment/data/repo/batch_embedding.py.
"""
from __future__ import annotations

import shutil
from pathlib import Path

INPUT_REPO = Path("../environment/data/repo")
OUTPUT_REPO = Path("repo")
REPO_FILE = OUTPUT_REPO / "batch_embedding.py"

FIXED_SOURCE = '''from __future__ import annotations


class HaystackError(Exception):
    pass


class DocumentStore:
    def __init__(self):
        self.calls = []

    def query_by_embedding(self, query_emb, filters=None, top_k=10, index=None, headers=None, scale_score=True):
        self.calls.append({"query_emb": query_emb, "filters": filters, "top_k": top_k, "index": index})
        return [{"embedding": query_emb, "filters": filters}]

    def query_by_embedding_batch(self, query_embs, filters=None, top_k=10, index=None, headers=None, scale_score=True):
        return query_by_embedding_batch(self, query_embs, filters, top_k, index, headers, scale_score)


def _normalize_filters(filters, count):
    if isinstance(filters, list):
        if len(filters) != count:
            raise HaystackError(
                "Number of filters does not match number of query_embs. Please provide as many filters as query_embs or a single filter."
            )
        return filters
    if filters is None:
        return [{} for _ in range(count)]
    return [filters for _ in range(count)]


def query_by_embedding_batch(store, query_embs, filters=None, top_k=10, index=None, headers=None, scale_score=True):
    normalized_filters = _normalize_filters(filters, len(query_embs))
    return [
        store.query_by_embedding(
            query_emb,
            filters=cur_filters,
            top_k=top_k,
            index=index,
            headers=headers,
            scale_score=scale_score,
        )
        for query_emb, cur_filters in zip(query_embs, normalized_filters)
    ]


def retrieve_batch(store, queries, embed_queries, filters=None, top_k=10, index=None):
    query_embs = embed_queries(queries)
    return store.query_by_embedding_batch(query_embs, filters=filters, top_k=top_k, index=index)
'''


def main() -> None:
    if not INPUT_REPO.exists():
        raise FileNotFoundError(f"Missing repo fixture at {INPUT_REPO.resolve()}")
    if OUTPUT_REPO.exists():
        shutil.rmtree(OUTPUT_REPO)
    shutil.copytree(INPUT_REPO, OUTPUT_REPO)
    REPO_FILE.write_text(FIXED_SOURCE, encoding="utf-8")
    print(f"Wrote fixed batch_embedding.py to {REPO_FILE}")


if __name__ == "__main__":
    main()
