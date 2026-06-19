# YAML Config Merge and Type Coercion Bug Detector

## Problem Statement

A Python application loads a YAML configuration file but receives incorrect data types due to YAML's implicit type coercion rules. For example:
- `yes`, `no`, `on`, `off` are parsed as booleans instead of strings
- `1.10` is parsed as the float `1.1` instead of the string `"1.10"`
- Bare `null` is parsed as `None` instead of an empty string
- Version strings and country codes are coerced unexpectedly

Your task is to:
1. **Reproduce** the type mismatch by loading the config and inspecting actual vs. expected types
2. **Identify** which fields have incorrect types due to YAML coercion
3. **Patch** the YAML by quoting ambiguous scalars to preserve intent
4. **Verify** the fixed config produces correct types via a test suite

## Input Files

All inputs are provided:

- **config.yaml** — A YAML configuration with type coercion bugs. Fields have wrong types when loaded with `yaml.safe_load()`.
- **app.py** — A Python module that loads the config and defines type expectations (e.g., `assert isinstance(config['version'], str)`).
- **test_config_types.py** — A partial test file with failing assertions. Your solution must make these tests pass.

## Output Files

Write all outputs:

- **config.yaml** — The patched YAML file with ambiguous scalars quoted to preserve correct types.
- **test_results.txt** — A summary of which fields were fixed and why (one line per field: `field_name: old_type -> new_type`).
- **verification_report.json** — A JSON object with keys:
  - `"fixed_fields"`: list of field names that were patched
  - `"type_checks_passed"`: boolean (true if all type assertions pass)
  - `"details"`: dict mapping field name to `{"original_type": str, "fixed_type": str, "yaml_fix": str}`

## Constraints

- Use `yaml.safe_load()` to parse the config; never use `yaml.load()`
- When writing the fixed YAML, use `yaml.safe_dump()` with `default_flow_style=False` and `sort_keys=False` to preserve readability and key order
- Quote ambiguous scalars (e.g., `"yes"`, `"1.10"`, `"null"`) to force them to be treated as strings
- All type fixes must be validated by running the test suite from `environment/data/test_config_types.py`
- The solution must be deterministic and reproducible

## Success Criteria

- The patched `config.yaml` loads without errors
- All fields in the patched config have the correct types (strings, integers, etc.) as expected by `environment/data/app.py`
- The test suite in `environment/data/test_config_types.py` passes with the fixed config
- The `verification_report.json` accurately documents which fields were fixed and their type transitions
