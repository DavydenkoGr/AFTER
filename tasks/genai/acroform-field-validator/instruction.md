# AcroForm Field Validator and API Schema Generator

## Problem Statement

You are given a PDF form template containing AcroForm fields. Your task is to:

1. **Extract** all AcroForm field definitions from the PDF (names, types, visibility, default values)
2. **Infer** Pydantic field types from PDF field types (text → str, checkbox → bool, radio → str, etc.)
3. **Validate** form field metadata and generate a Pydantic BaseModel that enforces constraints
4. **Generate** an OpenAI tool schema that accurately represents the form's fillable fields with proper JSON Schema types, constraints, and required status
5. **Validate** test cases: reject calls with missing required fields, type mismatches, and length violations; accept valid calls

## Input Format

**File**: `environment/data/form-template.pdf`

A PDF containing AcroForm fields. The PDF may include:
- Text fields (single-line and multi-line)
- Checkbox fields (boolean)
- Radio button groups (enumerated string values)
- Optional and required fields
- Fields with default values

## Output Format

Your solution must write the following files:

### 1. `field_inventory.json`

JSON object with extracted field metadata:
```json
{
  "fields": [
    {
      "name": "full_name",
      "type": "text",
      "required": true,
      "default": null,
      "constraints": {"min_length": 1, "max_length": 100}
    },
    {
      "name": "agree_terms",
      "type": "checkbox",
      "required": false,
      "default": false,
      "constraints": {}
    }
  ]
}
```

### 2. `pydantic_schema.json`

JSON representation of the generated Pydantic model schema:
```json
{
  "title": "FormData",
  "type": "object",
  "properties": {
    "full_name": {
      "type": "string",
      "title": "Full Name",
      "minLength": 1,
      "maxLength": 100
    },
    "agree_terms": {
      "type": "boolean",
      "title": "Agree Terms",
      "default": false
    }
  },
  "required": ["full_name"]
}
```

### 3. `openai_tool_schema.json`

OpenAI-compatible tool schema:
```json
{
  "type": "function",
  "function": {
    "name": "fill_form",
    "description": "Fill the PDF form with provided data",
    "parameters": {
      "type": "object",
      "properties": {
        "full_name": {
          "type": "string",
          "description": "Full Name",
          "minLength": 1,
          "maxLength": 100
        },
        "agree_terms": {
          "type": "boolean",
          "description": "Agree Terms"
        }
      },
      "required": ["full_name"]
    }
  }
}
```

### 4. `validation_results.json`

Results of validating test cases:
```json
{
  "test_cases": [
    {
      "case_id": "valid_case_1",
      "input": {"full_name": "John Doe", "agree_terms": true},
      "valid": true,
      "error": null
    },
    {
      "case_id": "missing_required",
      "input": {"agree_terms": true},
      "valid": false,
      "error": {"code": "validation_error", "message": "Field required", "details": {"field": "full_name"}}
    },
    {
      "case_id": "type_mismatch",
      "input": {"full_name": "John Doe", "agree_terms": "yes"},
      "valid": false,
      "error": {"code": "type_error", "message": "Input should be a valid boolean", "details": {"field": "agree_terms"}}
    }
  ]
}
```

## Constraints

- Use only Python 3.10+ standard library and the following packages: `pypdf`, `pydantic`
- No external API calls, network access, or GUI
- All field extraction must use the PDF's AcroForm structure (not visual layout)
- Pydantic validation must enforce all constraints extracted from the PDF
- OpenAI tool schema must follow the official specification for function calling
- Error responses must follow the canonical error response shape with `code`, `message`, and `details` fields
- All JSON output must be valid and parseable
