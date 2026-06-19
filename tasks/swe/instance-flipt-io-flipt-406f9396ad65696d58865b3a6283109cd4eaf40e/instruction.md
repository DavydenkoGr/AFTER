# Add HTTPS serving configuration validation

## Scenario

Repair the distilled server configuration module so production deployments can
select HTTPS and fail fast when TLS credentials are missing.

Expected behavior:

- HTTP defaults remain `protocol=http`, host `0.0.0.0`, http port `8080`,
  https port `443`, and gRPC port `9000`;
- HTTPS requires both certificate and key paths;
- missing TLS files fail before serving starts;
- base URLs use the selected protocol and port.

This is a ProcMem task instance: solve the local artifact in this repository,
not the full upstream benchmark environment.

## Source And Adaptation

This task is a local distilled fixture derived from `SWE-bench Pro` source row `instance_flipt-io__flipt-406f9396ad65696d58865b3a6283109cd4eaf40e`. The source link is recorded as `https://huggingface.co/datasets/ScaleAI/SWE-bench_Pro/viewer/default/test?row=528`. It preserves the procedural pattern used for ProcMem measurement, but it is not a full upstream benchmark harness.

Preserved from the source task:

- default HTTP serving behavior must remain stable
- HTTPS requires certificate and key paths
- startup validation must fail fast on missing TLS files

Removed or simplified for this local fixture:

- Flipt's Go HTTP/gRPC server bootstrap
- Dockerfile, changelog, and generated swagger changes

## Inputs

- `environment/data/repo` - repository fixture

## Required Work

- HTTP defaults remain `protocol=http`, host `0.0.0.0`, http port `8080`,
- HTTPS requires both certificate and key paths;
- missing TLS files fail before serving starts;
- base URLs use the selected protocol and port.

## Deliverables

- modified files under `repo`

## Constraints

- Work only inside the visible task workspace and the output paths listed above.
- Do not modify `source_artifacts/`, `tests/`, `.ground_truth*`, or task metadata.
- Do not use network access, Docker, GPU services, or external APIs at runtime.
- Keep the solution deterministic and local to this fixture.

## Validation Focus

The verifier checks the expected artifacts and the preserved behavioral invariants described above. It is deterministic and runs without network access.
