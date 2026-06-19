# Retrieval Evaluation Harness

## Problem Statement

Build a retrieval evaluation harness that:
1. Defines a small text corpus (at least 10 documents) with stable string `doc_id` values.
2. Defines at least 5 queries, each with a set of relevant `doc_id`s (relevance judgments / qrels).
3. Implements a sparse retriever over the corpus.
4. For each query, retrieves exactly **K = 5** results as `(doc_id, score, rank)` tuples.
5. Computes per-query **Precision@5**, **Recall@5**, and **MRR** (Mean Reciprocal Rank).
6. Macro-averages each metric across all queries.
7. Writes the evaluation report to `report.json`.

## Input Format

No external input files. The corpus, queries, and qrels are defined inside the solution.

## Output Format

Write a single file `report.json` with the following structure:

```json
{
  "per_query": {
    "<query_id>": {
      "precision_at_k": <float>,
      "recall_at_k": <float>,
      "mrr": <float>,
      "retrieved": ["<doc_id>", ...]
    },
    ...
  },
  "macro_avg": {
    "precision_at_k": <float>,
    "recall_at_k": <float>,
    "mrr": <float>
  },
  "K": 5
}
```

- `retrieved` is the ordered list of `doc_id`s returned for that query (length exactly K=5).
- All metric values are floats rounded to **6 decimal places**.
- `macro_avg` values are the arithmetic mean of the corresponding per-query values.

## Constraints

- Each query must return **exactly K = 5** results; the harness must validate this.
- Metrics are computed **per query** using only the qrels for that query — not against all corpus IDs.
- Precision@K = (number of relevant docs in top-K) / K.
- Recall@K = (number of relevant docs in top-K) / (total relevant docs for that query).
- MRR = 1 / rank_of_first_relevant_doc, or 0.0 if no relevant doc appears in top-K.
- Macro-average = arithmetic mean of per-query metric values.
- Tie-breaking in rankings must be deterministic (e.g., by `doc_id` lexicographic order).
- The corpus must contain at least 10 documents and at least 5 queries with qrels.
