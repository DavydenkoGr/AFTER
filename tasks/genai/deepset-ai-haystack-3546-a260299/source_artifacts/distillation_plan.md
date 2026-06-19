# Distillation plan: Batch dense embedding queries with aligned filters

This task is a compact local ProcMem fixture derived from the pinned source row.
It is not a full upstream benchmark harness.

## Preserved

- query_by_embedding_batch accepts many query embeddings
- a single filter is broadcast to all embeddings
- per-query filter lists must match the embedding count

## Removed

- Elasticsearch/OpenSearch msearch implementation details
- all dense retriever variants outside the batch-query contract

## Publication note

- Source license field: `Apache-2.0`
- Import strategy: `distill_fixture`
- Label as adapted/distilled in release tables.
