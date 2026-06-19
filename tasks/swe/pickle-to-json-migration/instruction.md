# Pickle-to-JSON Model Config Migration

## Problem Statement

Legacy ML systems stored model configuration objects as Python pickle files. Pickle is unsafe (arbitrary code execution on load) and non-portable (depends on local class definitions). Your task is to build a migration module that converts these legacy pickle configs into structured, portable JSON files.

## What to Build

Create a Python script `solution.py` that, when run, demonstrates the full migration lifecycle:

1. **Define a configuration object** with three logical groups of fields:
   - Hyperparameters (e.g., learning rate, number of layers, batch size, dropout rate, optimizer name)
   - Feature schema (e.g., a mapping of feature names to their data types)
   - Version metadata (e.g., model name, version string, creation timestamp)

2. **Simulate legacy state** by pickling one or more configuration objects to `.pkl` files.

3. **Migrate** each pickle file to a JSON file. The JSON must:
   - Store hyperparameters, feature schema, and version metadata as **three separate top-level keys**
   - Refuse to migrate any pickle that contains objects from unknown or non-portable classes (raise a descriptive error)
   - Be human-readable and loadable without any local class definitions

4. **Validate** the migration by loading the JSON back and comparing every field against the original in-memory object. Validation must confirm field-by-field equality and print a summary.

5. **Attempt rollback** of the JSON migration back to pickle. This must raise an informative error explaining why rollback is not possible (the original pickle is gone / the format is lossy in the reverse direction).

## Input

No external input files are required. The script generates its own test data.

## Output Files

The script must produce:
- At least one `.pkl` file (legacy format, intermediate artifact)
- At least one `.json` file (migrated format, final artifact)

The JSON file must have exactly three top-level keys corresponding to the three config groups. The values under each key must be plain JSON-serializable dicts.

## Constraints

- The JSON output must be valid JSON loadable with the standard library `json` module — no pickle, no custom deserializers.
- Migrating a pickle that contains an instance of an unrecognized/non-portable class must raise an exception with a message describing the problematic class.
- The rollback function must raise an exception (not silently fail) with a message that explains the limitation.
- Validation must compare all fields and raise an exception (or print a clear failure message and exit non-zero) if any field mismatches.
- The script must print human-readable progress messages to `migration_log.txt` as it runs each phase.
- All files are read and written using the specified filenames.
- The script must exit with code 0 on success.

## Evaluation Output Contract

For benchmark verification, the textual result described above must be persisted as `migration_log.txt`. The solution may also print the same text for interactive use, but pytest must verify the durable file artifact.
