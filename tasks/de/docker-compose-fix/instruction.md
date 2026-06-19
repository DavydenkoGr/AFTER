# Fix a Docker Compose Stack

## Problem Statement

You are given a broken `environment/data/docker-compose.yaml` file that defines three services: a Kafka broker (`kafka`), a DuckDB-based ETL consumer (`etl`), and a schema registry (`schema-registry`). The file has four structural bugs that must be corrected.

Your task is to:
1. Parse the broken compose file.
2. Identify and fix all four bugs (described below).
3. Write the corrected compose file as `docker-compose-fixed.yaml`.
4. Write a Python validation script `validate.py` that loads `docker-compose-fixed.yaml` and asserts the fixed config is structurally sound (exits with code 0 on success, non-zero on failure).

## The Four Bugs

**Bug 1 — Missing top-level volumes declaration**: One or more named volumes are referenced inside service `volumes:` blocks but are not declared under the top-level `volumes:` key. Add the missing declarations.

**Bug 2 — depends_on without health condition**: At least one service uses `depends_on` referencing another service but does not specify `condition: service_healthy`. Upgrade the dependency to use `condition: service_healthy`.

**Bug 3 — Healthcheck uses curl in an alpine image**: At least one service based on an alpine image has a healthcheck command that calls `curl`, which is not present in alpine images. Replace it with a command that is available in alpine (such as `wget` or `nc`).

**Bug 4 — Broken port mapping**: At least one service has a port mapping where the host port and container port are swapped or otherwise incorrect. The ETL service must expose host port `8080` mapped to container port `8080`, and the schema registry must expose host port `8081` mapped to container port `8081`.

## Input

- `environment/data/docker-compose.yaml` — the provided broken compose file.

## Output

- `docker-compose-fixed.yaml` — the corrected compose file.
- `validate.py` — a Python script that loads `docker-compose-fixed.yaml` with `yaml.safe_load`, checks all four invariants, and exits 0 if all pass.

## Constraints

- Use `yaml.safe_load` to read YAML and `yaml.safe_dump` to write it.
- The fixed file must be valid YAML parseable by `yaml.safe_load`.
- `validate.py` must be a standalone Python script (no external dependencies beyond `pyyaml`).
- Do not remove any services, environment variables, or other configuration that is not part of the four bugs.
- The top-level `volumes:` key must exist and contain every named volume referenced in any service.
- Every `depends_on` entry must specify `condition: service_healthy`.
- No healthcheck command in any service may contain the string `curl`.
- Port mappings must follow `"host_port:container_port"` format with the correct values as described above.
