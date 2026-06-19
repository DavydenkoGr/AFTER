# Per-Query Metadata-Filtered Batch Retriever

## Problem Statement

You are given a small document corpus where each document has a text body and metadata fields (`category` and `year`). Your task is to implement a **batch retrieval system** that:

1. Represents documents and queries as dense embedding vectors (simple bag-of-words dot-product similarity is fine).
2. Accepts a list of query embeddings and a `filters` argument that can be either:
   - A single `dict` (or `None`), which is broadcast to every query in the batch.
   - A `list` of per-query filter dicts, which must have **exactly** the same length as the query list — raise a `ValueError` with a message containing both lengths if they differ. Do **not** silently truncate, pad, or recycle.
3. For each query, restricts the candidate pool to documents that match the query's filter (all key-value pairs in the filter dict must match the document's metadata), then ranks the filtered candidates by descending similarity score.
4. Returns one ranked list of `(doc_id, score)` tuples per query.

## Input Format

No external input files are required. The corpus, embeddings, and queries are all defined inside your script.

Build a corpus of **at least 10 documents**, each with:
- `doc_id` (string)
- `text` (string)
- `category` (one of: `"science"`, `"history"`, `"tech"`)
- `year` (integer, e.g. 2020–2023)

Create **at least 6 queries** with embeddings, and exercise the following scenarios in a demonstration run:
- Broadcast a single filter dict to all queries.
- Supply a per-query list of filter dicts (one per query).
- Attempt a mismatched list (wrong length) and catch the `ValueError`.

## Output Format

Write results to **`results.json`** — a JSON object with three top-level keys:

```
{
  "broadcast": [ [[doc_id, score], ...], ... ],   // one list per query
  "per_query":  [ [[doc_id, score], ...], ... ],   // one list per query
  "error_message": "<the ValueError message text>"
}
```

Each inner list contains `[doc_id, score]` pairs sorted by descending score (ties broken by `doc_id` lexicographically ascending). Only documents that pass the filter appear in a query's result list. A query with no matching documents produces an empty list `[]`.

## Constraints

- The `ValueError` message must contain both the filter list length and the query list length as integers.
- Filtering must happen **before** scoring (do not score documents that fail the filter).
- Tie-breaking must be deterministic: descending score, then ascending `doc_id`.
- The output file must be valid JSON readable by `json.load`.
- Use only the Python standard library (no third-party packages required).
