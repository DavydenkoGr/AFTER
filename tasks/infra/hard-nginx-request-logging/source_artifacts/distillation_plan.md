# Distillation plan: Configure Nginx request logging and rate limits

This task converts a previously blocked Tier B source row into a compact local fixture.
It is not a full upstream benchmark harness.

## Preserved

- runtime web-server configuration
- logging/rate-limit/custom-error requirements
- text config verifier

## Removed

- system-level /etc/nginx write and live Nginx smoke test

## Release note

- Import strategy: `distill_fixture`
- Source license field: `NOASSERTION`
- Keep unsealed until provenance/license review is complete.
