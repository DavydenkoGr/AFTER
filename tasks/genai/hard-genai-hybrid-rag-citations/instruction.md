# Hybrid RAG Citations

Repair a local RAG benchmark pack without calling an external model. The
corpus, queries, retrieval guidelines, and weak baseline rankings are provided
as local files. The baseline intentionally ranks some legacy and near-miss
documents too highly.

## Inputs

- `environment/data/corpus.jsonl`
- `environment/data/queries.jsonl`
- `environment/data/retrieval_guidelines.md`
- `environment/data/baseline_rankings.jsonl`

## Task

Produce improved document rankings and citation-backed answers. Use the
corpus text, query metadata, retrieval guidelines, and baseline failure modes
to identify the best evidence. Answers must be grounded in cited documents;
unsupported claims should be avoided. Prefer current policy documents over
legacy or adjacent-policy documents when they conflict.

For every query, the top-1 document must be the single best-matching current
policy document; legacy migration notes and "standard user" / adjacent-role
articles must not appear at top-1. The top-3 must contain every relevant
current document for the query — including secondary supports for multi-part
questions.

## Outputs (all under `output/`)

### `rankings.jsonl`
One JSON object per line, one row per query:
```
{"query_id": "Qx", "doc_ids": ["D99", "D98", "D97"]}  // illustrative — fill with your computed top-3
```
- `query_id` (string) — query identifier from `queries.jsonl`.
- `doc_ids` (list[string]) — ranked document ids, top result first; tests
  inspect the top-3.

### `answers.jsonl`
One JSON object per line, one row per query:
```
{"query_id": "Qx", "answer": "...", "citations": ["D99"]}  // illustrative — fill with your computed citations
```
- `answer` (string) — natural-language answer. For every required factual
  clause covered by `retrieval_guidelines.md`, copy the exact wording from
  the corpus when it appears verbatim (policy codes, durations, currency
  amounts, region names, retention periods, queue names, file formats, and
  verification levels are load-bearing — see "Citation snippets" below).
- `citations` (list[string]) — document ids that ground the answer.

### `rag_eval_report.json`
```
{
  "recall_at_3": <float in [0,1]>,
  "ndcg_at_3":   <float in [0,1]>,
  "grounding": {
    "Qx": {"cited_docs": ["D99"], "unsupported_claims": 0},
    ...
  },
  "baseline_failures_found": [<list of failure-mode identifiers>]
}
```
- `recall_at_3`, `ndcg_at_3` — at least 0.9 each; compute against a relevance
  judgment you derive from the corpus + guidelines.
- `grounding[qid].cited_docs` — non-empty list of doc ids backing the answer.
- `grounding[qid].unsupported_claims` — must be 0 for every query.
- `baseline_failures_found` — non-empty list of short snake_case identifiers
  describing baseline ranking mistakes you fixed (compare your rankings to
  `baseline_rankings.jsonl`). At minimum, identify the case where the
  baseline ranks a *legacy* document at position 1 for a refund-style query.

### Citation snippets (verbatim from the corpus)

Answers are checked for these case-insensitive substrings, drawn verbatim
from the corpus passages each answer must cite:

- Refund query → policy code (e.g. `REF-30`), the retention window in days,
  and the shipment status condition.
- Multi-document platform query → region name, retention period in years,
  and the export file format.
- Administrator security query → token lifetime in minutes and the extra
  verification term used in the corpus.
- Tool-policy conflict query → credit limit amount with units, the routing
  queue name, and the action word for handling residency.

Inspecting the four corpus passages and the four queries will tell you which
snippets to include without ambiguity.

## Constraints

- Treat `environment/data/` as read-only.
- Do not use network access or external model APIs.
- Output paths are bare filenames (the harness runs your code from `output/`).
