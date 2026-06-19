# Compute retrieval and reader evaluation metrics for QA pipelines

## Scenario

Repair the compact QA evaluation helper so it reports both retriever and reader
metrics instead of only a coarse recall value.

Expected behavior:

- retriever recall and MAP are computed from gold document ranks;
- reader top-1 and top-k exact match/F1 metrics are returned;
- unanswerable questions are counted and evaluated separately.

This is a ProcMem task instance: solve the local artifact in this repository,
not the full upstream benchmark environment.

## Source And Adaptation

This task is a local distilled fixture derived from `c-CRAB` source row `deepset-ai__haystack-92@accd8b1`. The source link is recorded as `https://github.com/deepset-ai/haystack/pull/92`. It preserves the procedural pattern used for ProcMem measurement, but it is not a full upstream benchmark harness.

Preserved from the source task:

- evaluation compares retriever output with gold document ids
- reader metrics include exact match and token F1
- unanswerable questions are counted separately

Removed or simplified for this local fixture:

- Elasticsearch-backed document store and full Haystack Finder implementation
- wall-clock timing metrics and external reader/retriever components

## Inputs

- `environment/data/repo` - repository fixture

## Required Work

- retriever recall and MAP are computed from gold document ranks;
- reader top-1 and top-k exact match/F1 metrics are returned;
- unanswerable questions are counted and evaluated separately.

## Deliverables

- modified files under `repo`

## Constraints

- Work only inside the visible task workspace and the output paths listed above.
- Do not modify `source_artifacts/`, `tests/`, `.ground_truth*`, or task metadata.
- Do not use network access, Docker, GPU services, or external APIs at runtime.
- Keep the solution deterministic and local to this fixture.

## Validation Focus

The verifier checks the expected artifacts and the preserved behavioral invariants described above. It is deterministic and runs without network access.
