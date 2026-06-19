#!/usr/bin/env python3
import json
from pathlib import Path
import pytest


def test_field_inventory_exists():
    """Test that field_inventory.json is created."""
    output_dir = Path(__file__).parent.parent / "output"
    inventory_file = output_dir / "field_inventory.json"
    assert inventory_file.exists(), "field_inventory.json not found"


def test_field_inventory_structure():
    """Test that field_inventory.json has correct structure."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "field_inventory.json") as f:
        data = json.load(f)

    assert "fields" in data, "Missing 'fields' key"
    assert isinstance(data["fields"], list), "'fields' should be a list"
    assert len(data["fields"]) > 0, "Should have at least one field"

    # Check field structure
    for field in data["fields"]:
        assert "name" in field, "Field missing 'name'"
        assert "type" in field, "Field missing 'type'"
        assert "required" in field, "Field missing 'required'"
        assert "default" in field, "Field missing 'default'"
        assert "constraints" in field, "Field missing 'constraints'"
        assert isinstance(field["constraints"], dict), "constraints should be a dict"


def test_field_inventory_contains_expected_fields():
    """Test that extracted fields match PDF form fields."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "field_inventory.json") as f:
        data = json.load(f)

    field_names = {field["name"] for field in data["fields"]}
    # Expected fields from the generated PDF
    expected_fields = {"full_name", "email", "agree_terms", "country"}
    assert field_names == expected_fields, f"Field names mismatch. Got {field_names}, expected {expected_fields}"


def test_field_types_are_valid():
    """Test that field types are valid Python types."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "field_inventory.json") as f:
        data = json.load(f)

    valid_types = {"str", "bool", "int", "float"}
    for field in data["fields"]:
        assert field["type"] in valid_types, f"Invalid type '{field['type']}' for field '{field['name']}'"


def test_pydantic_schema_exists():
    """Test that pydantic_schema.json is created."""
    output_dir = Path(__file__).parent.parent / "output"
    schema_file = output_dir / "pydantic_schema.json"
    assert schema_file.exists(), "pydantic_schema.json not found"


def test_pydantic_schema_structure():
    """Test that pydantic_schema.json has correct structure."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "pydantic_schema.json") as f:
        schema = json.load(f)

    assert "type" in schema, "Missing 'type' key"
    assert schema["type"] == "object", "Schema type should be 'object'"
    assert "properties" in schema, "Missing 'properties' key"
    assert "required" in schema, "Missing 'required' key"
    assert isinstance(schema["required"], list), "'required' should be a list"


def test_pydantic_schema_properties():
    """Test that pydantic schema properties are valid."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "pydantic_schema.json") as f:
        schema = json.load(f)

    properties = schema["properties"]
    assert len(properties) > 0, "Should have at least one property"

    for prop_name, prop_schema in properties.items():
        assert "type" in prop_schema, f"Property '{prop_name}' missing 'type'"
        valid_json_types = {"string", "boolean", "integer", "number", "array", "object"}
        assert prop_schema["type"] in valid_json_types, f"Invalid JSON type for '{prop_name}'"


def test_pydantic_schema_required_fields():
    """Test that required fields are marked correctly."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "pydantic_schema.json") as f:
        schema = json.load(f)

    # full_name should be required
    assert "full_name" in schema["required"], "full_name should be required"


def test_openai_tool_schema_exists():
    """Test that openai_tool_schema.json is created."""
    output_dir = Path(__file__).parent.parent / "output"
    schema_file = output_dir / "openai_tool_schema.json"
    assert schema_file.exists(), "openai_tool_schema.json not found"


def test_openai_tool_schema_structure():
    """Test that openai_tool_schema.json has correct OpenAI structure."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "openai_tool_schema.json") as f:
        schema = json.load(f)

    assert "type" in schema, "Missing 'type' key"
    assert schema["type"] == "function", "Schema type should be 'function'"
    assert "function" in schema, "Missing 'function' key"

    func = schema["function"]
    assert "name" in func, "Function missing 'name'"
    assert "description" in func, "Function missing 'description'"
    assert "parameters" in func, "Function missing 'parameters'"

    params = func["parameters"]
    assert params["type"] == "object", "Parameters type should be 'object'"
    assert "properties" in params, "Parameters missing 'properties'"
    assert "required" in params, "Parameters missing 'required'"


def test_openai_tool_schema_function_name():
    """Test that OpenAI tool has correct function name."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "openai_tool_schema.json") as f:
        schema = json.load(f)

    assert schema["function"]["name"] == "fill_form", "Function name should be 'fill_form'"


def test_openai_tool_schema_parameters():
    """Test that OpenAI tool parameters match Pydantic schema."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "openai_tool_schema.json") as f:
        openai_schema = json.load(f)

    with open(output_dir / "pydantic_schema.json") as f:
        pydantic_schema = json.load(f)

    openai_props = openai_schema["function"]["parameters"]["properties"]
    pydantic_props = pydantic_schema["properties"]

    assert set(openai_props.keys()) == set(pydantic_props.keys()), "Property names should match"


def test_validation_results_exists():
    """Test that validation_results.json is created."""
    output_dir = Path(__file__).parent.parent / "output"
    results_file = output_dir / "validation_results.json"
    assert results_file.exists(), "validation_results.json not found"


def test_validation_results_structure():
    """Test that validation_results.json has correct structure."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "validation_results.json") as f:
        data = json.load(f)

    assert "test_cases" in data, "Missing 'test_cases' key"
    assert isinstance(data["test_cases"], list), "'test_cases' should be a list"
    assert len(data["test_cases"]) > 0, "Should have at least one test case"


def test_validation_results_test_case_structure():
    """Test that each test case has correct structure."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "validation_results.json") as f:
        data = json.load(f)

    for test_case in data["test_cases"]:
        assert "case_id" in test_case, "Test case missing 'case_id'"
        assert "input" in test_case, "Test case missing 'input'"
        assert "valid" in test_case, "Test case missing 'valid'"
        assert "error" in test_case, "Test case missing 'error'"
        assert isinstance(test_case["valid"], bool), "'valid' should be boolean"


def test_validation_results_error_structure():
    """Test that error objects have correct structure."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "validation_results.json") as f:
        data = json.load(f)

    for test_case in data["test_cases"]:
        if not test_case["valid"]:
            error = test_case["error"]
            assert error is not None, "Invalid test case should have error"
            assert "code" in error, "Error missing 'code'"
            assert "message" in error, "Error missing 'message'"
            assert "details" in error, "Error missing 'details'"
            assert isinstance(error["details"], dict), "Error details should be dict"


def test_validation_accepts_valid_cases():
    """Test that valid cases are marked as valid."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "validation_results.json") as f:
        data = json.load(f)

    valid_cases = [tc for tc in data["test_cases"] if tc["case_id"].startswith("valid_")]
    assert len(valid_cases) > 0, "Should have at least one valid test case"

    for test_case in valid_cases:
        assert test_case["valid"] is True, f"Case {test_case['case_id']} should be valid"
        assert test_case["error"] is None, f"Valid case {test_case['case_id']} should have no error"


def test_validation_rejects_missing_required():
    """Test that missing required fields are rejected."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "validation_results.json") as f:
        data = json.load(f)

    missing_required = [tc for tc in data["test_cases"] if "missing_required" in tc["case_id"]]
    assert len(missing_required) > 0, "Should have missing_required test case"

    for test_case in missing_required:
        assert test_case["valid"] is False, "Missing required field should be invalid"
        assert test_case["error"] is not None, "Should have error for missing required field"
        assert test_case["error"]["code"] == "validation_error", "Error code should be validation_error"


def test_validation_rejects_type_mismatch():
    """Test that type mismatches are rejected."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "validation_results.json") as f:
        data = json.load(f)

    type_mismatch = [tc for tc in data["test_cases"] if "type_mismatch" in tc["case_id"]]
    assert len(type_mismatch) > 0, "Should have type_mismatch test case"

    for test_case in type_mismatch:
        assert test_case["valid"] is False, "Type mismatch should be invalid"
        assert test_case["error"] is not None, "Should have error for type mismatch"
        assert test_case["error"]["code"] == "type_error", "Error code should be type_error"


def test_validation_rejects_empty_required():
    """Test that empty required fields are rejected."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "validation_results.json") as f:
        data = json.load(f)

    empty_required = [tc for tc in data["test_cases"] if "empty_required" in tc["case_id"]]
    assert len(empty_required) > 0, "Should have empty_required test case"

    for test_case in empty_required:
        assert test_case["valid"] is False, "Empty required field should be invalid"
        assert test_case["error"] is not None, "Should have error for empty required field"


def test_all_json_files_are_valid():
    """Test that all output JSON files are valid and parseable."""
    output_dir = Path(__file__).parent.parent / "output"
    json_files = [
        "field_inventory.json",
        "pydantic_schema.json",
        "openai_tool_schema.json",
        "validation_results.json",
    ]

    for json_file in json_files:
        file_path = output_dir / json_file
        assert file_path.exists(), f"{json_file} not found"

        with open(file_path) as f:
            try:
                json.load(f)
            except json.JSONDecodeError as e:
                pytest.fail(f"{json_file} is not valid JSON: {e}")


def test_field_inventory_field_types_match_pdf():
    """Test that field types are correctly inferred from PDF."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "field_inventory.json") as f:
        data = json.load(f)

    field_map = {field["name"]: field for field in data["fields"]}

    # Text fields should be str type
    assert field_map["full_name"]["type"] == "str", "full_name should be str"
    assert field_map["email"]["type"] == "str", "email should be str"

    # Checkbox should be bool type
    assert field_map["agree_terms"]["type"] == "bool", "agree_terms should be bool"

    # Radio/choice should be str type
    assert field_map["country"]["type"] == "str", "country should be str"


def test_required_fields_are_marked_correctly():
    """Test that required status is correctly set."""
    output_dir = Path(__file__).parent.parent / "output"
    with open(output_dir / "field_inventory.json") as f:
        data = json.load(f)

    field_map = {field["name"]: field for field in data["fields"]}

    # full_name should be required
    assert field_map["full_name"]["required"] is True, "full_name should be required"

    # Other fields may be optional
    assert isinstance(field_map["email"]["required"], bool), "email required status should be boolean"
