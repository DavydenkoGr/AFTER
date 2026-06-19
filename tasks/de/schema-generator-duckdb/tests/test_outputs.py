import json
import os
import pytest


@pytest.fixture(scope="module")
def schemas():
    with open("output/tool_schemas.json") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def unsupported_type_check():
    with open("output/unsupported_type_check.json") as f:
        return json.load(f)


# ── Basic execution ──────────────────────────────────────────────────────────

def test_output_file_exists():
    assert os.path.exists("output/tool_schemas.json")


def test_unsupported_type_check_file_exists():
    assert os.path.exists("output/unsupported_type_check.json")


def test_output_file_is_valid_json():
    with open("output/tool_schemas.json") as f:
        data = json.load(f)
    assert isinstance(data, list)




# ── Array length ─────────────────────────────────────────────────────────────

def test_exactly_three_schemas(schemas):
    assert len(schemas) == 3


# ── Tool ordering ────────────────────────────────────────────────────────────

def test_first_tool_is_run_duckdb_query(schemas):
    assert schemas[0]["name"] == "run_duckdb_query"


def test_second_tool_is_export_parquet_partition(schemas):
    assert schemas[1]["name"] == "export_parquet_partition"


def test_third_tool_is_reconcile_row_counts(schemas):
    assert schemas[2]["name"] == "reconcile_row_counts"


# ── Top-level schema structure ────────────────────────────────────────────────

def test_each_schema_has_name_description_parameters(schemas):
    for s in schemas:
        assert "name" in s
        assert "description" in s
        assert "parameters" in s


def test_parameters_type_is_object(schemas):
    for s in schemas:
        assert s["parameters"]["type"] == "object"


def test_parameters_has_properties_and_required(schemas):
    for s in schemas:
        assert "properties" in s["parameters"]
        assert "required" in s["parameters"]


# ── run_duckdb_query ─────────────────────────────────────────────────────────

def test_run_duckdb_query_required_params(schemas):
    tool = schemas[0]
    required = tool["parameters"]["required"]
    assert "sql" in required
    assert "database_path" in required


def test_run_duckdb_query_optional_not_in_required(schemas):
    tool = schemas[0]
    required = tool["parameters"]["required"]
    assert "timeout_seconds" not in required
    assert "read_only" not in required


def test_run_duckdb_query_exactly_two_required(schemas):
    tool = schemas[0]
    assert len(tool["parameters"]["required"]) == 2


def test_run_duckdb_query_all_params_in_properties(schemas):
    tool = schemas[0]
    props = tool["parameters"]["properties"]
    for name in ["sql", "database_path", "timeout_seconds", "read_only"]:
        assert name in props


def test_run_duckdb_query_sql_is_string_type(schemas):
    props = schemas[0]["parameters"]["properties"]
    assert props["sql"]["type"] == "string"


def test_run_duckdb_query_timeout_is_integer_type(schemas):
    props = schemas[0]["parameters"]["properties"]
    assert props["timeout_seconds"]["type"] == "integer"


def test_run_duckdb_query_read_only_is_boolean_type(schemas):
    props = schemas[0]["parameters"]["properties"]
    assert props["read_only"]["type"] == "boolean"


# ── export_parquet_partition ──────────────────────────────────────────────────

def test_export_parquet_required_params(schemas):
    tool = schemas[1]
    required = tool["parameters"]["required"]
    assert "sql" in required
    assert "output_dir" in required
    assert "partition_cols" in required


def test_export_parquet_exactly_three_required(schemas):
    tool = schemas[1]
    assert len(tool["parameters"]["required"]) == 3


def test_export_parquet_optional_not_in_required(schemas):
    tool = schemas[1]
    required = tool["parameters"]["required"]
    assert "compression" not in required
    assert "row_group_size" not in required


def test_export_parquet_partition_cols_is_array(schemas):
    props = schemas[1]["parameters"]["properties"]
    assert props["partition_cols"]["type"] == "array"


def test_export_parquet_partition_cols_items_is_string(schemas):
    props = schemas[1]["parameters"]["properties"]
    assert props["partition_cols"]["items"] == {"type": "string"}


def test_export_parquet_row_group_size_is_integer(schemas):
    props = schemas[1]["parameters"]["properties"]
    assert props["row_group_size"]["type"] == "integer"


def test_export_parquet_all_params_in_properties(schemas):
    props = schemas[1]["parameters"]["properties"]
    for name in ["sql", "output_dir", "partition_cols", "compression", "row_group_size"]:
        assert name in props


# ── reconcile_row_counts ──────────────────────────────────────────────────────

def test_reconcile_required_params(schemas):
    tool = schemas[2]
    required = tool["parameters"]["required"]
    assert "source_query" in required
    assert "target_query" in required


def test_reconcile_exactly_two_required(schemas):
    tool = schemas[2]
    assert len(tool["parameters"]["required"]) == 2


def test_reconcile_optional_not_in_required(schemas):
    tool = schemas[2]
    required = tool["parameters"]["required"]
    assert "tolerance" not in required
    assert "as_of" not in required
    assert "tags" not in required


def test_reconcile_tolerance_is_number(schemas):
    props = schemas[2]["parameters"]["properties"]
    assert props["tolerance"]["type"] == "number"


def test_reconcile_as_of_is_datetime_format(schemas):
    props = schemas[2]["parameters"]["properties"]
    assert props["as_of"]["type"] == "string"
    assert props["as_of"]["format"] == "date-time"


def test_reconcile_tags_is_array_of_strings(schemas):
    props = schemas[2]["parameters"]["properties"]
    assert props["tags"]["type"] == "array"
    assert props["tags"]["items"] == {"type": "string"}


def test_reconcile_all_params_in_properties(schemas):
    props = schemas[2]["parameters"]["properties"]
    for name in ["source_query", "target_query", "tolerance", "as_of", "tags"]:
        assert name in props


# ── JSON Schema Draft-7 validation ────────────────────────────────────────────

def test_schemas_valid_against_draft7(schemas):
    try:
        import jsonschema
    except ImportError:
        pytest.skip("jsonschema not installed")

    meta_schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "type": "object",
        "required": ["name", "description", "parameters"],
        "properties": {
            "name": {"type": "string"},
            "description": {"type": "string"},
            "parameters": {
                "type": "object",
                "required": ["type", "properties", "required"],
                "properties": {
                    "type": {"type": "string", "const": "object"},
                    "properties": {"type": "object"},
                    "required": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
            },
        },
    }
    for schema in schemas:
        jsonschema.validate(instance=schema, schema=meta_schema)


# ── Description fields present ────────────────────────────────────────────────

def test_all_properties_have_description_field(schemas):
    for schema in schemas:
        for param_name, param_schema in schema["parameters"]["properties"].items():
            assert "description" in param_schema, (
                f"Missing description for {schema['name']}.{param_name}"
            )


# ── Unknown type raises error ─────────────────────────────────────────────────

def test_unknown_type_check_is_valid_json_object(unsupported_type_check):
    assert isinstance(unsupported_type_check, dict)


def test_unknown_type_causes_error(unsupported_type_check):
    assert unsupported_type_check["raised"] is True
    assert unsupported_type_check["exception_type"] in {"KeyError", "ValueError"}


# ── Required list is a list, not null ─────────────────────────────────────────

def test_required_is_always_a_list(schemas):
    for schema in schemas:
        assert isinstance(schema["parameters"]["required"], list)


# ── No duplicate entries in required ─────────────────────────────────────────

def test_no_duplicate_required_entries(schemas):
    for schema in schemas:
        required = schema["parameters"]["required"]
        assert len(required) == len(set(required)), (
            f"Duplicate entries in required for {schema['name']}"
        )
