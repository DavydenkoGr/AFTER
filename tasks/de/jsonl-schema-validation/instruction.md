# JSONL Fine-Tuning Dataset Validator with Message Schema Enforcement

## Problem Statement

You are given a JSONL file containing chat messages intended for fine-tuning. Each line should represent a standalone JSON object with a specific message structure. Your task is to:

1. **Read and parse** the JSONL file line-by-line
2. **Validate each line** against a strict schema for ChatML messages
3. **Produce two outputs**:
   - A clean JSONL file containing only valid records, preserving original line order and IDs
   - A violations JSON file mapping each invalid line to its row index, field, and the constraint that failed

## Input Format

**File**: `environment/data/messages.jsonl`

Each line is a JSON object representing a single message. The expected structure includes:
- `role`: Must be one of `"user"`, `"assistant"`, or `"system"`
- `content`: A non-empty string (must have length > 0)
- `id` (optional): A unique identifier for the message
- Additional metadata fields are allowed but not required

## Output Format

### 1. Clean JSONL (`clean_messages.jsonl`)
- Contains only lines that passed all validation checks
- Each line is a valid, standalone JSON object
- Lines appear in their original order from the input file
- Must be re-parseable line-by-line

### 2. Violations JSON (`violations.json`)
- A JSON array of violation objects
- Each violation object contains:
  - `line_index`: The zero-based row number of the invalid line in the input file
  - `field`: The name of the field that failed validation (e.g., `"role"`, `"content"`, or `"<parse>"` for JSON parse errors)
  - `check`: The type of constraint that failed (e.g., `"required"`, `"enum"`, `"non_empty"`, `"parse_error"`, `"type_error"`)
  - `value`: The actual value found (or `null` if the field was missing or unparseable)
- Violations are ordered by line index
- If a line has multiple violations, each is a separate entry in the array

## Validation Rules

1. **JSON Parsing**: Each line must be valid JSON. If a line cannot be parsed, record a violation with `field: "<parse>"` and `check: "parse_error"`.
2. **Required Fields**: `role` and `content` must be present in every message.
3. **Role Enum**: The `role` field must be exactly one of: `"user"`, `"assistant"`, `"system"`.
4. **Content Non-Empty**: The `content` field must be a string with length > 0.
5. **Type Checks**: `role` and `content` must be strings. If either is not a string, record a type violation.

## Constraints

- Process the file line-by-line to handle large datasets efficiently
- Preserve the original line order in the clean output
- Each violation must be traceable to its source line index
- The clean JSONL file must contain zero invalid records
- All output JSON must be valid and re-parseable
- Use deterministic validation (no randomness, no external APIs)

## Example

**Input** (`environment/data/messages.jsonl`):
```
{"role": "user", "content": "Hello", "id": 1}
{"role": "assistant", "content": "Hi there"}
{"role": "invalid_role", "content": "Bad"}
{"role": "user", "content": ""}
{"malformed json
```

**Output** (`clean_messages.jsonl`):
```
{"role": "user", "content": "Hello", "id": 1}
{"role": "assistant", "content": "Hi there"}
```

**Output** (`violations.json`):
```json
[
  {"line_index": 2, "field": "role", "check": "enum", "value": "invalid_role"},
  {"line_index": 3, "field": "content", "check": "non_empty", "value": ""},
  {"line_index": 4, "field": "<parse>", "check": "parse_error", "value": null}
]
```
