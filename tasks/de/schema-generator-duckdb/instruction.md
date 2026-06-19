# OpenAI Tool Schema Generator for DuckDB Query Tools

## Problem Statement

You must implement a schema generator that converts declarative Python descriptors into valid OpenAI function-calling JSON schemas, then use it to register three data-engineering tools.

## What to Build

### 1. Schema Generator

Implement a function that accepts a tool descriptor (a plain Python dictionary) and returns a JSON-compatible dictionary representing an OpenAI function-calling schema.

A tool descriptor has this shape:
```python
{
    "name": "<tool_name>",
    "description": "<human-readable description>",
    "parameters": [
        {
            "name": "<param_name>",
            "type": "<type_string>",
            "description": "<param description>",
            # optional key:
            "default": <some_value>
        },
        ...
    ]
}
```

The generator must:
- Map each parameter's `type` string to the correct JSON Schema type fragment. Supported type strings are: `str`, `int`, `float`, `bool`, `list[str]`, and `datetime`.
- Raise a `KeyError` (or equivalent) for any unrecognized type string.
- Place parameters that have **no** `default` key into a `required` list.
- Parameters **with** a `default` key must **not** appear in `required`.
- Preserve the `description` field for each parameter in the output schema.

The output schema for each tool must have this top-level structure:
```
{
  "name": ...,
  "description": ...,
  "parameters": {
    "type": "object",
    "properties": { ... },
    "required": [ ... ]
  }
}
```

### 2. Three Tool Definitions

Define descriptors for exactly these three tools and generate their schemas:

**Tool 1 — `run_duckdb_query`**
- Executes a SQL query against a DuckDB database.
- Required parameters: `sql` (string), `database_path` (string)
- Optional parameters: `timeout_seconds` (integer, default `30`), `read_only` (boolean, default `True`)

**Tool 2 — `export_parquet_partition`**
- Exports a query result to a partitioned Parquet file.
- Required parameters: `sql` (string), `output_dir` (string), `partition_cols` (list of strings)
- Optional parameters: `compression` (string, default `"snappy"`), `row_group_size` (integer, default `122880`)

**Tool 3 — `reconcile_row_counts`**
- Compares row counts between two DuckDB tables or queries.
- Required parameters: `source_query` (string), `target_query` (string)
- Optional parameters: `tolerance` (float, default `0.0`), `as_of` (datetime, default `"2024-01-01T00:00:00"`), `tags` (list of strings, default `[]`)

### 3. Output

Write all three generated schemas to a single file named **`tool_schemas.json`** as a JSON array (list of three schema objects), in the order: `run_duckdb_query`, `export_parquet_partition`, `reconcile_row_counts`.

Also write the JSON array to `tool_schemas_console.json` (pretty-printed with indent=2).

Write an additional file named **`unsupported_type_check.json`** containing the result of calling your schema generator with a descriptor that uses an unsupported parameter type string, for example `"uuid"`. The file must be a JSON object:

```json
{
  "raised": true,
  "exception_type": "KeyError"
}
```

`exception_type` may be `"KeyError"` or `"ValueError"`, matching the exception your generator raises. If the generator does not raise for the unsupported type, write `"raised": false`.

## Constraints

- Each schema must be valid against JSON Schema Draft-7.
- The `required` array must contain **exactly** the parameters that have no default.
- The `properties` object must contain **all** parameters (both required and optional).
- The `parameters.type` field must be `"object"`.
- For `list[str]` parameters, the JSON Schema fragment must include both a `type` of `"array"` and an `items` sub-object specifying string items.
- For `datetime` parameters, the JSON Schema fragment must use `type: "string"` with `format: "date-time"`.
- No external libraries beyond Python's standard library and `jsonschema` may be used.
- The output file must be valid JSON parseable by `json.loads`.
- `unsupported_type_check.json` must reflect the behaviour of the actual schema generator implementation.

## Evaluation Output Contract

For benchmark verification, the textual result described above must be persisted as `tool_schemas_console.json`. The solution may also print the same text for interactive use, but pytest must verify the durable file artifact.
