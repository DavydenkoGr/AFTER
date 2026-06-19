# JSON Config Migration: v1 to v2 Format

## Problem Statement

You are given a v1 application configuration file (`environment/data/v1_config.json`) that uses a **flat key-value structure** where keys follow a `domain.setting` naming convention (e.g., `database.host`, `cache.ttl`, `logging.level`). Your task is to build a migration CLI module (`solution.py`) that:

1. Converts the flat v1 config into a **v2 nested structure** grouped by domain prefix.
2. Can reverse the transformation (v2 → v1 flat structure).
3. Validates that no keys or values are lost during either direction of migration.
4. Writes output files atomically.

## Input Format

`environment/data/v1_config.json` — a JSON object with flat string keys in `domain.setting` format:

```json
{
  "database.host": "localhost",
  "database.port": 5432,
  "cache.ttl": 300,
  "logging.level": "INFO"
}
```

All keys contain exactly one dot separator. Values may be strings, integers, floats, or booleans.

## Output Files

Your module must produce the following files when run:

- **`v2_config.json`** — the v2 nested config produced by migrating up from `environment/data/v1_config.json`.
- **`v1_restored.json`** — the v1 flat config produced by migrating down from `v2_config.json`.
- **`migration_report.json`** — a report summarizing both migrations.

### v2 Format

The v2 config groups settings under their domain key:

```json
{
  "database": {
    "host": "localhost",
    "port": 5432
  },
  "cache": {
    "ttl": 300
  },
  "logging": {
    "level": "INFO"
  }
}
```

### v1_restored Format

Identical structure to `environment/data/v1_config.json` — a flat JSON object with `domain.setting` keys. The restored v1 must be **byte-for-byte equivalent** in terms of key-value pairs (same keys, same values, same types).

### migration_report.json Format

```json
{
  "up": {
    "status": "ok",
    "source_key_count": 10,
    "result_key_count": 10,
    "domains": ["cache", "database", "logging"]
  },
  "down": {
    "status": "ok",
    "source_key_count": 10,
    "result_key_count": 10
  },
  "roundtrip_valid": true
}
```

- `source_key_count` and `result_key_count` count **leaf values** (not domain groups).
- `domains` is a sorted list of domain names found in the v2 config.
- `roundtrip_valid` is `true` if and only if `v1_restored.json` has exactly the same key-value pairs as `environment/data/v1_config.json`.
- `status` is `"ok"` if validation passes, `"error"` with an `"error"` field if it fails.

## Constraints

- All keys in `environment/data/v1_config.json` contain exactly one dot.
- The migration must preserve all values with exact type fidelity (integers stay integers, booleans stay booleans, etc.).
- Output JSON files must be written with 2-space indentation and keys sorted alphabetically.
- If validation fails at any step, write `status: "error"` in the report and leave any previously written output file untouched if it might be corrupted.
- The module must handle at least 3 distinct domains and at least 12 total keys in the input.
