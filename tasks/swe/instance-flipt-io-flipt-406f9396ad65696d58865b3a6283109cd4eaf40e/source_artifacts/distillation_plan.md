# Distillation plan: Add HTTPS serving configuration validation

This task is a compact local ProcMem fixture derived from the pinned source row.
It is not a full upstream SWE-bench Pro harness.

## Preserved

- default HTTP serving behavior must remain stable
- HTTPS requires certificate and key paths
- startup validation must fail fast on missing TLS files

## Removed

- Flipt's Go HTTP/gRPC server bootstrap
- Dockerfile, changelog, and generated swagger changes

## Publication note

- Source license field: `NOASSERTION`
- Import strategy: `distill_fixture`
- Label as adapted/distilled in release tables.
