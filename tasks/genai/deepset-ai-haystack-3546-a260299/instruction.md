# Batch dense embedding queries with aligned filters

## Scenario

Repair the dense retrieval helper so multiple query embeddings can be sent
through a batch query path while preserving filter alignment.

Expected behavior:

- a single filter dictionary is applied to every query embedding;
- a list of filters must have the same length as the query embeddings;
- batch retrieval delegates to the store's batch method rather than open-coding
  unrelated retrieval logic.

This is a ProcMem task instance: solve the local artifact in this repository,
not the full upstream benchmark environment.

## Source And Adaptation

This task is a local distilled fixture derived from `c-CRAB` source row `deepset-ai__haystack-3546@a260299`. The source link is recorded as `https://github.com/deepset-ai/haystack/pull/3546`. It preserves the procedural pattern used for ProcMem measurement, but it is not a full upstream benchmark harness.

Preserved from the source task:

- query_by_embedding_batch accepts many query embeddings
- a single filter is broadcast to all embeddings
- per-query filter lists must match the embedding count

Removed or simplified for this local fixture:

- Elasticsearch/OpenSearch msearch implementation details
- all dense retriever variants outside the batch-query contract

## Inputs

- `environment/data/repo` - repository fixture

## Required Work

- a single filter dictionary is applied to every query embedding;
- a list of filters must have the same length as the query embeddings;
- batch retrieval delegates to the store's batch method rather than open-coding

## Deliverables

- modified files under `repo`

## Constraints

- Work only inside the visible task workspace and the output paths listed above.
- Do not modify `source_artifacts/`, `tests/`, `.ground_truth*`, or task metadata.
- Do not use network access, Docker, GPU services, or external APIs at runtime.
- Keep the solution deterministic and local to this fixture.

## Validation Focus

The verifier checks the expected artifacts and the preserved behavioral invariants described above. It is deterministic and runs without network access.
