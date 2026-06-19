#!/usr/bin/env python3
"""Pickle-to-JSON Model Config Migration

Follows the serialization migration pattern:
  1. Define ModelConfig dataclass
  2. save_legacy  -> pickle
  3. migrate_to_json -> structured JSON (3 top-level keys)
  4. validate_migration -> load/readback + field comparison
  5. rollback -> informative error (not possible)
"""

import atexit as _sb_atexit
import sys as _sb_sys
from pathlib import Path as _sb_Path


class _SbBenchOutputTee:
    def __init__(self, *streams):
        self._streams = streams

    def write(self, data):
        for stream in self._streams:
            stream.write(data)
        return len(data)

    def flush(self):
        for stream in self._streams:
            stream.flush()

    @property
    def encoding(self):
        return getattr(_sb_sys.__stdout__, "encoding", "utf-8")


def _capture_output(artifact_name):
    output_dir = _sb_Path.cwd() if _sb_Path.cwd().name == "output" else _sb_Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    artifact = output_dir / artifact_name
    stream = artifact.open("w", encoding="utf-8")
    _sb_sys.stdout = _SbBenchOutputTee(_sb_sys.stdout, stream)
    _sb_atexit.register(stream.flush)


if __name__ == "__main__":
    _capture_output('migration_log.txt')


import dataclasses
import datetime
import json
import pickle
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclasses.dataclass
class ModelConfig:
    """Portable ML model configuration."""
    # Hyperparameters
    learning_rate: float
    num_layers: int
    batch_size: int
    dropout_rate: float
    optimizer: str

    # Feature schema
    feature_schema: dict  # {feature_name: dtype_string}

    # Version metadata
    model_name: str
    version: str
    created_at: str  # ISO-8601 string


# ---------------------------------------------------------------------------
# Non-portable class for demonstration (must be at module level to be picklable)
# ---------------------------------------------------------------------------

class _LocalSecret:
    """A non-portable class used to demonstrate migration refusal."""
    pass


# ---------------------------------------------------------------------------
# Phase 1 – simulate legacy state
# ---------------------------------------------------------------------------

def save_legacy(config: ModelConfig, path: str) -> None:
    """Pickle a ModelConfig to *path* (legacy format)."""
    with open(path, "wb") as fh:
        pickle.dump(config, fh, protocol=4)
    print(f"[legacy]   Pickled config -> {path}")


# ---------------------------------------------------------------------------
# Phase 2 – migrate
# ---------------------------------------------------------------------------

# Allowlist of classes that are considered portable / safe to migrate.
_PORTABLE_CLASSES = {ModelConfig}


def _load_and_validate_pickle(pickle_path: str) -> ModelConfig:
    """Load a pickle and raise if it contains non-portable classes."""
    with open(pickle_path, "rb") as fh:
        obj = pickle.load(fh)

    if type(obj) not in _PORTABLE_CLASSES:
        raise TypeError(
            f"Migration refused: pickle contains an instance of "
            f"'{type(obj).__qualname__}' which is not in the portable-class "
            f"allowlist {[c.__qualname__ for c in _PORTABLE_CLASSES]}. "
            f"Remove the dependency on local classes before migrating."
        )
    return obj


def migrate_to_json(pickle_path: str, json_path: str) -> None:
    """Load *pickle_path*, validate portability, write structured JSON to *json_path*.

    The JSON has exactly three top-level keys:
      - "hyperparameters"
      - "feature_schema"
      - "version_metadata"
    """
    print(f"[migrate]  Loading pickle: {pickle_path}")
    config = _load_and_validate_pickle(pickle_path)

    structured = {
        "hyperparameters": {
            "learning_rate": config.learning_rate,
            "num_layers": config.num_layers,
            "batch_size": config.batch_size,
            "dropout_rate": config.dropout_rate,
            "optimizer": config.optimizer,
        },
        "feature_schema": dict(config.feature_schema),
        "version_metadata": {
            "model_name": config.model_name,
            "version": config.version,
            "created_at": config.created_at,
        },
    }

    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(structured, fh, indent=2)

    print(f"[migrate]  JSON written  -> {json_path}")


# ---------------------------------------------------------------------------
# Phase 3 – validate
# ---------------------------------------------------------------------------

def validate_migration(original: ModelConfig, json_path: str) -> None:
    """Load *json_path* and compare every field against *original*.

    Raises ValueError on any mismatch; prints a success summary otherwise.
    """
    print(f"[validate] Reading back  : {json_path}")
    with open(json_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    # Reconstruct a flat dict from the three sections
    hp = data["hyperparameters"]
    fs = data["feature_schema"]
    vm = data["version_metadata"]

    checks = [
        ("learning_rate",  original.learning_rate,  hp["learning_rate"]),
        ("num_layers",     original.num_layers,      hp["num_layers"]),
        ("batch_size",     original.batch_size,      hp["batch_size"]),
        ("dropout_rate",   original.dropout_rate,    hp["dropout_rate"]),
        ("optimizer",      original.optimizer,        hp["optimizer"]),
        ("feature_schema", original.feature_schema,  fs),
        ("model_name",     original.model_name,      vm["model_name"]),
        ("version",        original.version,          vm["version"]),
        ("created_at",     original.created_at,       vm["created_at"]),
    ]

    failures = []
    for field, expected, actual in checks:
        if expected != actual:
            failures.append(f"  {field}: expected {expected!r}, got {actual!r}")
        else:
            print(f"[validate]   OK  {field}")

    if failures:
        raise ValueError(
            "Migration validation FAILED – field mismatches:\n" + "\n".join(failures)
        )

    print("[validate] All fields match. Migration validated successfully.")


# ---------------------------------------------------------------------------
# Phase 4 – rollback (not possible)
# ---------------------------------------------------------------------------

def rollback(json_path: str) -> None:
    """Attempt rollback of a JSON migration back to pickle.

    Always raises NotImplementedError because:
    - The original pickle file is no longer required to exist.
    - JSON -> pickle round-trip would re-introduce the unsafe format.
    - The migration is intentionally one-way (lossy in the reverse direction).
    """
    raise NotImplementedError(
        f"Rollback of '{json_path}' is not possible. "
        "Reasons: (1) The original pickle artifact may have been deleted as "
        "part of the migration. (2) Reconstructing a pickle from JSON would "
        "re-introduce an unsafe, non-portable format. (3) The migration is "
        "intentionally one-way — the JSON is the canonical artifact. "
        "If you need the previous state, restore from a version-controlled "
        "backup of the original pickle file."
    )


# ---------------------------------------------------------------------------
# Demo / main
# ---------------------------------------------------------------------------

def main() -> None:
    # ------------------------------------------------------------------
    # Build a sample config
    # ------------------------------------------------------------------
    config = ModelConfig(
        learning_rate=0.001,
        num_layers=4,
        batch_size=64,
        dropout_rate=0.25,
        optimizer="adam",
        feature_schema={
            "age": "float32",
            "income": "float64",
            "category": "int8",
            "label": "int32",
        },
        model_name="fraud_detector",
        version="1.3.0",
        created_at="2024-01-15T10:30:00Z",
    )

    pickle_path = "model_config.pkl"
    json_path   = "model_config.json"

    # Phase 1 – legacy
    print("=" * 60)
    print("PHASE 1: Save legacy pickle")
    print("=" * 60)
    save_legacy(config, pickle_path)

    # Phase 2 – migrate
    print()
    print("=" * 60)
    print("PHASE 2: Migrate pickle -> JSON")
    print("=" * 60)
    migrate_to_json(pickle_path, json_path)

    # Phase 3 – validate
    print()
    print("=" * 60)
    print("PHASE 3: Validate migration")
    print("=" * 60)
    validate_migration(config, json_path)

    # Phase 4 – demonstrate rollback refusal
    print()
    print("=" * 60)
    print("PHASE 4: Attempt rollback (expected to fail)")
    print("=" * 60)
    try:
        rollback(json_path)
    except NotImplementedError as exc:
        print(f"[rollback] Correctly refused: {exc}")

    # Demonstrate refusal to migrate non-portable class
    print()
    print("=" * 60)
    print("PHASE 5: Demonstrate non-portable class refusal")
    print("=" * 60)

    bad_pickle = "bad_config.pkl"
    with open(bad_pickle, "wb") as fh:
        pickle.dump(_LocalSecret(), fh)

    try:
        migrate_to_json(bad_pickle, "bad_config.json")
    except TypeError as exc:
        print(f"[migrate]  Correctly refused non-portable class: {exc}")

    print()
    print("Migration lifecycle complete. Exiting with code 0.")


if __name__ == "__main__":
    main()
    sys.exit(0)
