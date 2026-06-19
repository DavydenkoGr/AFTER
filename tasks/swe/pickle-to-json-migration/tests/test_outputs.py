"""Behavioral tests for the Pickle-to-JSON Model Config Migration solution."""
import json
from pathlib import Path

import pytest


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def output_dir():
    return Path("output")


@pytest.fixture(scope="module")
def migration_log(output_dir):
    log = output_dir / "migration_log.txt"
    return log.read_text() if log.exists() else ""


# ---------------------------------------------------------------------------
# 2. Output files exist
# ---------------------------------------------------------------------------

def test_pickle_file_created(output_dir):
    pkl_files = list(Path("output").glob("*.pkl"))
    assert len(pkl_files) >= 1, "Expected at least one .pkl file to be created"


def test_json_file_created(output_dir):
    json_files = list(Path("output").glob("*.json"))
    assert len(json_files) >= 1, "Expected at least one .json file to be created"


# ---------------------------------------------------------------------------
# 3. JSON structure – exactly three top-level keys
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def migrated_json(output_dir):
    # Find the main migrated JSON (not the bad one)
    candidates = [f for f in Path("output").glob("*.json") if "bad" not in f.name]
    assert candidates, "No non-bad JSON file found"
    with open(candidates[0]) as fh:
        return json.load(fh)


def test_json_has_exactly_three_top_level_keys(migrated_json):
    assert len(migrated_json) == 3, (
        f"Expected exactly 3 top-level keys, got {list(migrated_json.keys())}"
    )


def test_json_has_hyperparameters_key(migrated_json):
    assert "hyperparameters" in migrated_json


def test_json_has_feature_schema_key(migrated_json):
    assert "feature_schema" in migrated_json


def test_json_has_version_metadata_key(migrated_json):
    assert "version_metadata" in migrated_json


# ---------------------------------------------------------------------------
# 4. Hyperparameters content
# ---------------------------------------------------------------------------

def test_hyperparameters_is_dict(migrated_json):
    assert isinstance(migrated_json["hyperparameters"], dict)


def test_hyperparameters_learning_rate(migrated_json):
    hp = migrated_json["hyperparameters"]
    assert "learning_rate" in hp
    assert isinstance(hp["learning_rate"], (int, float))
    assert hp["learning_rate"] > 0


def test_hyperparameters_num_layers(migrated_json):
    hp = migrated_json["hyperparameters"]
    assert "num_layers" in hp
    assert isinstance(hp["num_layers"], int)
    assert hp["num_layers"] > 0


def test_hyperparameters_batch_size(migrated_json):
    hp = migrated_json["hyperparameters"]
    assert "batch_size" in hp
    assert isinstance(hp["batch_size"], int)
    assert hp["batch_size"] > 0


def test_hyperparameters_dropout_rate(migrated_json):
    hp = migrated_json["hyperparameters"]
    assert "dropout_rate" in hp
    assert 0.0 <= hp["dropout_rate"] <= 1.0


def test_hyperparameters_optimizer(migrated_json):
    hp = migrated_json["hyperparameters"]
    assert "optimizer" in hp
    assert isinstance(hp["optimizer"], str)
    assert len(hp["optimizer"]) > 0


# ---------------------------------------------------------------------------
# 5. Feature schema content
# ---------------------------------------------------------------------------

def test_feature_schema_is_dict(migrated_json):
    assert isinstance(migrated_json["feature_schema"], dict)


def test_feature_schema_non_empty(migrated_json):
    assert len(migrated_json["feature_schema"]) > 0


def test_feature_schema_values_are_strings(migrated_json):
    for k, v in migrated_json["feature_schema"].items():
        assert isinstance(k, str), f"Key {k!r} is not a string"
        assert isinstance(v, str), f"Value {v!r} for key {k!r} is not a string"


# ---------------------------------------------------------------------------
# 6. Version metadata content
# ---------------------------------------------------------------------------

def test_version_metadata_is_dict(migrated_json):
    assert isinstance(migrated_json["version_metadata"], dict)


def test_version_metadata_model_name(migrated_json):
    vm = migrated_json["version_metadata"]
    assert "model_name" in vm
    assert isinstance(vm["model_name"], str)
    assert len(vm["model_name"]) > 0


def test_version_metadata_version(migrated_json):
    vm = migrated_json["version_metadata"]
    assert "version" in vm
    assert isinstance(vm["version"], str)


def test_version_metadata_created_at(migrated_json):
    vm = migrated_json["version_metadata"]
    assert "created_at" in vm
    assert isinstance(vm["created_at"], str)


# ---------------------------------------------------------------------------
# 7. JSON is loadable without local classes
# ---------------------------------------------------------------------------

def test_json_loadable_with_stdlib_only(output_dir):
    """The JSON must be loadable using only the standard library json module."""
    candidates = [f for f in Path("output").glob("*.json") if "bad" not in f.name]
    for json_file in candidates:
        with open(json_file) as fh:
            data = json.load(fh)  # must not raise
        assert isinstance(data, dict)


# ---------------------------------------------------------------------------
# 8. Migration log messages – progress reporting
# ---------------------------------------------------------------------------

def test_log_mentions_pickle(migration_log):
    assert "pkl" in migration_log.lower() or "pickle" in migration_log.lower()


def test_log_mentions_json(migration_log):
    assert "json" in migration_log.lower()


def test_log_mentions_validate(migration_log):
    assert "valid" in migration_log.lower()


def test_log_mentions_rollback(migration_log):
    # Either the word rollback or a refusal message should appear
    assert "rollback" in migration_log.lower() or "not possible" in migration_log.lower()


def test_log_mentions_non_portable_refusal(migration_log):
    # The non-portable class refusal message should appear somewhere
    assert (
        "refused" in migration_log.lower()
        or "non-portable" in migration_log.lower()
        or "not in the portable" in migration_log.lower()
        or "migration refused" in migration_log.lower()
    )


# ---------------------------------------------------------------------------
# 9. Validation correctness – values round-trip
# ---------------------------------------------------------------------------

def test_learning_rate_value(migrated_json):
    """The known learning rate 0.001 must survive the round-trip."""
    hp = migrated_json["hyperparameters"]
    assert abs(hp["learning_rate"] - 0.001) < 1e-9


def test_num_layers_value(migrated_json):
    assert migrated_json["hyperparameters"]["num_layers"] == 4


def test_batch_size_value(migrated_json):
    assert migrated_json["hyperparameters"]["batch_size"] == 64


def test_model_name_value(migrated_json):
    assert migrated_json["version_metadata"]["model_name"] == "fraud_detector"


def test_version_value(migrated_json):
    assert migrated_json["version_metadata"]["version"] == "1.3.0"


def test_feature_schema_keys(migrated_json):
    fs = migrated_json["feature_schema"]
    for expected_key in ["age", "income", "category", "label"]:
        assert expected_key in fs, f"Missing feature key: {expected_key}"


def test_feature_schema_dtypes(migrated_json):
    fs = migrated_json["feature_schema"]
    assert fs["age"] == "float32"
    assert fs["income"] == "float64"
    assert fs["category"] == "int8"
    assert fs["label"] == "int32"


# ---------------------------------------------------------------------------
# 10. Rollback raises – verified via migration log message
# ---------------------------------------------------------------------------

def test_rollback_refusal_message_in_log(migration_log):
    # The rollback refusal message must be printed
    assert "not possible" in migration_log.lower() or "rollback" in migration_log.lower()


# ---------------------------------------------------------------------------
# 11. No bad_config.json should be created (migration refused)
# ---------------------------------------------------------------------------

def test_bad_config_json_not_created(output_dir):
    bad_json = Path("output") / "bad_config.json"
    assert not bad_json.exists(), (
        "bad_config.json should NOT exist because migration of non-portable class must be refused"
    )
