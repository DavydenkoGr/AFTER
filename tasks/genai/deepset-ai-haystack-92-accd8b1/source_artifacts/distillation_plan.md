# Distillation plan: Compute retrieval and reader evaluation metrics for QA pipelines

This task is a compact local ProcMem fixture derived from the pinned source row.
It is not a full upstream benchmark harness.

## Preserved

- evaluation compares retriever output with gold document ids
- reader metrics include exact match and token F1
- unanswerable questions are counted separately

## Removed

- Elasticsearch-backed document store and full Haystack Finder implementation
- wall-clock timing metrics and external reader/retriever components

## Publication note

- Source license field: `Apache-2.0`
- Import strategy: `distill_fixture`
- Label as adapted/distilled in release tables.
