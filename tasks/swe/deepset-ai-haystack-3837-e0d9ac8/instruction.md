# Warn only on unusually long preprocessed documents

## Scenario

Repair the preprocessor audit so it emits a warning only when a processed
document exceeds the configured maximum character threshold.

Expected behavior:

- long documents produce an actionable warning containing document id, actual
  length, and threshold;
- documents at or below the threshold produce no warning;
- the threshold is configurable per `PreProcessor` instance.

The warning string MUST contain the substrings `Document <id> is <length> characters long after preprocessing` and `maximum length should be <threshold>` (literal substrings, no formatting variation).

This is a ProcMem task instance: solve the local artifact in this repository,
not the full upstream benchmark environment.

## Source And Adaptation

This task is a local distilled fixture derived from `c-CRAB` source row `deepset-ai__haystack-3837@e0d9ac8`. The source link is recorded as `https://github.com/deepset-ai/haystack/pull/3837`. It preserves the procedural pattern used for ProcMem measurement, but it is not a full upstream benchmark harness.

Preserved from the source task:

- long-document warning is emitted after preprocessing
- threshold is configurable per PreProcessor instance
- normal-length documents do not produce warning noise

Removed or simplified for this local fixture:

- full Haystack Document model and pipeline stack
- unrelated preprocessor splitting modes outside the length audit invariant

## Inputs

- `environment/data/repo` - repository fixture

## Required Work

- long documents produce an actionable warning containing document id, actual
- documents at or below the threshold produce no warning;
- the threshold is configurable per `PreProcessor` instance.

## Deliverables

- modified files under `repo`

## Constraints

- Work only inside the visible task workspace and the output paths listed above.
- Do not modify `source_artifacts/`, `tests/`, `.ground_truth*`, or task metadata.
- Do not use network access, Docker, GPU services, or external APIs at runtime.
- Keep the solution deterministic and local to this fixture.

## Validation Focus

The verifier checks the expected artifacts and the preserved behavioral invariants described above. It is deterministic and runs without network access.
