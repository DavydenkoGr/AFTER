#!/usr/bin/env python3
import json
from pathlib import Path
from typing import Any, Optional, Dict, List
from pypdf import PdfReader
from pydantic import BaseModel, Field, StrictBool, ValidationError, create_model
from pydantic.json_schema import model_json_schema

# Get the root directory (script location)
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / 'environment' / 'data'
OUTPUT_DIR = ROOT / 'output'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Type mapping from PDF field types to Python types
PDF_TYPE_MAP = {
    "/Tx": "str",      # Text field
    "/Ch": "str",      # Choice field (radio/dropdown)
    "/Btn": "bool",    # Button/checkbox
    "/Sig": "str",     # Signature
}

OPENAI_TYPE_MAP = {
    "str": {"type": "string"},
    "int": {"type": "integer"},
    "float": {"type": "number"},
    "bool": {"type": "boolean"},
    "list[str]": {"type": "array", "items": {"type": "string"}},
}


def extract_fields_from_pdf(pdf_path: Path) -> Dict[str, Any]:
    """Extract AcroForm fields from PDF."""
    reader = PdfReader(pdf_path)
    fields = reader.get_fields()

    if not fields:
        return {"fields": []}

    field_list = []
    for field_name, field_obj in fields.items():
        field_type = field_obj.get("/FT", "")
        field_flags = field_obj.get("/Ff", 0)

        # Check if field is required (bit 1 of Ff)
        # Bit 1 set means required
        is_required = bool(field_flags & 2)

        # Infer Python type from PDF field type
        python_type = PDF_TYPE_MAP.get(field_type, "str")

        # Extract constraints
        constraints = {}
        if python_type == "str":
            # Try to infer length constraints from MaxLen if present
            max_len = field_obj.get("/MaxLen")
            if max_len:
                constraints["max_length"] = max_len
            constraints["min_length"] = 1 if is_required else 0

        field_info = {
            "name": field_name,
            "type": python_type,
            "required": is_required,
            "default": None,
            "constraints": constraints,
        }
        field_list.append(field_info)

    return {"fields": field_list}


def generate_pydantic_model(field_inventory: Dict[str, Any]) -> tuple:
    """Generate Pydantic model from field inventory."""
    fields_dict = {}
    python_types = {
        "str": str,
        "int": int,
        "float": float,
        "bool": StrictBool,
    }

    for field in field_inventory["fields"]:
        field_name = field["name"]
        field_type = field["type"]
        annotation = python_types.get(field_type, str)
        is_required = field["required"]
        constraints = field["constraints"]

        # Build Field with constraints
        field_kwargs = {}
        if field_type == "str":
            if "min_length" in constraints:
                field_kwargs["min_length"] = constraints["min_length"]
            if "max_length" in constraints:
                field_kwargs["max_length"] = constraints["max_length"]

        if is_required:
            if field_kwargs:
                fields_dict[field_name] = (annotation, Field(**field_kwargs))
            else:
                fields_dict[field_name] = (annotation, ...)
        else:
            default_val = None if field_type == "str" else False
            if field_kwargs:
                field_kwargs["default"] = default_val
                fields_dict[field_name] = (annotation, Field(**field_kwargs))
            else:
                fields_dict[field_name] = (annotation, default_val)

    # Create dynamic Pydantic model
    FormModel = create_model("FormData", **fields_dict)
    return FormModel, fields_dict


def generate_openai_tool_schema(pydantic_model: type) -> Dict[str, Any]:
    """Generate OpenAI tool schema from Pydantic model."""
    schema = model_json_schema(pydantic_model)

    properties = schema.get("properties", {})
    required = schema.get("required", [])

    # Build OpenAI-compatible parameters
    parameters = {
        "type": "object",
        "properties": properties,
        "required": required,
    }

    return {
        "type": "function",
        "function": {
            "name": "fill_form",
            "description": "Fill the PDF form with provided data",
            "parameters": parameters,
        },
    }


def validate_test_cases(pydantic_model: type) -> List[Dict[str, Any]]:
    """Validate test cases against the Pydantic model."""
    test_cases = [
        {
            "case_id": "valid_case_1",
            "input": {"full_name": "John Doe", "email": "john@example.com", "agree_terms": True, "country": "USA"},
        },
        {
            "case_id": "valid_case_2",
            "input": {"full_name": "Jane Smith", "email": "jane@example.com"},
        },
        {
            "case_id": "missing_required",
            "input": {"email": "test@example.com"},
        },
        {
            "case_id": "type_mismatch_bool",
            "input": {"full_name": "John Doe", "email": "john@example.com", "agree_terms": "yes"},
        },
        {
            "case_id": "empty_required_field",
            "input": {"full_name": "", "email": "test@example.com"},
        },
    ]

    results = []
    for test_case in test_cases:
        case_id = test_case["case_id"]
        input_data = test_case["input"]

        try:
            pydantic_model(**input_data)
            results.append({
                "case_id": case_id,
                "input": input_data,
                "valid": True,
                "error": None,
            })
        except ValidationError as e:
            # Extract first error
            errors = e.errors()
            if errors:
                first_error = errors[0]
                field_name = first_error["loc"][0] if first_error["loc"] else "unknown"
                error_type = first_error["type"]

                # Map error type to code
                if error_type == "missing":
                    code = "validation_error"
                    message = "Field required"
                elif error_type == "string_type":
                    code = "type_error"
                    message = "Input should be a valid string"
                elif error_type == "bool_type":
                    code = "type_error"
                    message = "Input should be a valid boolean"
                elif "string_too_short" in error_type:
                    code = "validation_error"
                    message = "String should have at least 1 characters"
                else:
                    code = "validation_error"
                    message = first_error.get("msg", "Validation failed")

                results.append({
                    "case_id": case_id,
                    "input": input_data,
                    "valid": False,
                    "error": {
                        "code": code,
                        "message": message,
                        "details": {"field": str(field_name)},
                    },
                })
            else:
                results.append({
                    "case_id": case_id,
                    "input": input_data,
                    "valid": False,
                    "error": {
                        "code": "validation_error",
                        "message": "Validation failed",
                        "details": {},
                    },
                })

    return results


def main():
    """Main execution function."""
    # Read PDF and extract fields
    pdf_path = DATA_DIR / 'form-template.pdf'
    field_inventory = extract_fields_from_pdf(pdf_path)

    # Write field inventory
    with open(OUTPUT_DIR / 'field_inventory.json', 'w') as f:
        json.dump(field_inventory, f, indent=2)

    # Generate Pydantic model
    pydantic_model, fields_dict = generate_pydantic_model(field_inventory)

    # Write Pydantic schema
    pydantic_schema = model_json_schema(pydantic_model)
    with open(OUTPUT_DIR / 'pydantic_schema.json', 'w') as f:
        json.dump(pydantic_schema, f, indent=2)

    # Generate OpenAI tool schema
    openai_schema = generate_openai_tool_schema(pydantic_model)
    with open(OUTPUT_DIR / 'openai_tool_schema.json', 'w') as f:
        json.dump(openai_schema, f, indent=2)

    # Validate test cases
    validation_results = validate_test_cases(pydantic_model)
    with open(OUTPUT_DIR / 'validation_results.json', 'w') as f:
        json.dump({"test_cases": validation_results}, f, indent=2)

    print("Successfully generated:")
    print("  - field_inventory.json")
    print("  - pydantic_schema.json")
    print("  - openai_tool_schema.json")
    print("  - validation_results.json")


if __name__ == "__main__":
    main()
