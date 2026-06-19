# mlflow__mlflow.93dab383.test_dependencies_schema.7019486f.lv1

## Scenario

You are given a localized FeatureBench task mutation in `repo`.
The data generator applies the source task patch and removes the visible source
tests from the working copy. Repair the missing or broken implementation inside
the localized repository.

This is a ProcMem task instance: solve the local artifact in this repository,
not the full upstream benchmark environment.

## Source And Adaptation

This task is a local distilled fixture derived from `FeatureBench` source row `mlflow__mlflow.93dab383.test_dependencies_schema.7019486f.lv1`. The source link is recorded as `https://huggingface.co/datasets/LiberCoders/FeatureBench/viewer/default/full?row=17`. It preserves the procedural pattern used for ProcMem measurement, but it is not a full upstream benchmark harness.

Preserved from the source task:

- implementing the public interface requested by the source task
- matching the hidden behavioral contract rather than only file shape
- keeping the repair scoped to the localized repository fixture

Removed or simplified for this local fixture:

- External service, network, or source-checkout requirements at evaluation time
- Heavyweight upstream harness setup and non-essential repository history
- Private, oversized, or runtime-specific data not needed for the local verifier

## Inputs

- `environment/data/repo/` - visible local fixture prepared by `data_generator.py`

## Required Work

- Inspect the visible local fixture.
- Apply the smallest change that satisfies the preserved behavioral invariant.
- Write the repaired local repository files listed below.

## Deliverables

- repaired repository files under `repo/`

## Constraints

- Work only inside the visible task workspace and the files listed above.
- Do not modify `source_artifacts/`, `tests/`, `.ground_truth*`, or task metadata.
- Do not use network access, Docker, GPU services, or external APIs at runtime.
- Keep the solution deterministic and local to this fixture.

## Validation Focus

The verifier checks the expected artifacts and the preserved behavioral invariants described above. It is deterministic and runs without network access.
