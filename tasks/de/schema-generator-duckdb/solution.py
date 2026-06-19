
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
    _capture_output('tool_schemas_console.json')

import json
import sys

# Type mapping from descriptor type strings to JSON Schema fragments
TYPE_MAP = {
    "str": {"type": "string"},
    "int": {"type": "integer"},
    "float": {"type": "number"},
    "bool": {"type": "boolean"},
    "list[str]": {"type": "array", "items": {"type": "string"}},
    "datetime": {"type": "string", "format": "date-time"},
}


def tool_schema(desc):
    """Convert a declarative tool descriptor into an OpenAI function-calling JSON schema."""
    properties = {}
    required = []
    for p in desc["parameters"]:
        # This will raise KeyError for unknown types, as required
        type_fragment = TYPE_MAP[p["type"]]
        properties[p["name"]] = {
            **type_fragment,
            "description": p.get("description", ""),
        }
        if "default" not in p:
            required.append(p["name"])
    return {
        "name": desc["name"],
        "description": desc["description"],
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": required,
        },
    }


# Tool descriptors
TOOL_DESCRIPTORS = [
    {
        "name": "run_duckdb_query",
        "description": "Executes a SQL query against a DuckDB database.",
        "parameters": [
            {
                "name": "sql",
                "type": "str",
                "description": "The SQL query to execute.",
            },
            {
                "name": "database_path",
                "type": "str",
                "description": "Path to the DuckDB database file.",
            },
            {
                "name": "timeout_seconds",
                "type": "int",
                "description": "Query timeout in seconds.",
                "default": 30,
            },
            {
                "name": "read_only",
                "type": "bool",
                "description": "Open the database in read-only mode.",
                "default": True,
            },
        ],
    },
    {
        "name": "export_parquet_partition",
        "description": "Exports a query result to a partitioned Parquet file.",
        "parameters": [
            {
                "name": "sql",
                "type": "str",
                "description": "The SQL query whose results will be exported.",
            },
            {
                "name": "output_dir",
                "type": "str",
                "description": "Directory where Parquet partitions will be written.",
            },
            {
                "name": "partition_cols",
                "type": "list[str]",
                "description": "Columns to partition the output by.",
            },
            {
                "name": "compression",
                "type": "str",
                "description": "Parquet compression codec.",
                "default": "snappy",
            },
            {
                "name": "row_group_size",
                "type": "int",
                "description": "Number of rows per Parquet row group.",
                "default": 122880,
            },
        ],
    },
    {
        "name": "reconcile_row_counts",
        "description": "Compares row counts between two DuckDB tables or queries.",
        "parameters": [
            {
                "name": "source_query",
                "type": "str",
                "description": "SQL query for the source dataset.",
            },
            {
                "name": "target_query",
                "type": "str",
                "description": "SQL query for the target dataset.",
            },
            {
                "name": "tolerance",
                "type": "float",
                "description": "Acceptable fractional difference in row counts.",
                "default": 0.0,
            },
            {
                "name": "as_of",
                "type": "datetime",
                "description": "Timestamp for point-in-time reconciliation.",
                "default": "2024-01-01T00:00:00",
            },
            {
                "name": "tags",
                "type": "list[str]",
                "description": "Optional metadata tags for this reconciliation run.",
                "default": [],
            },
        ],
    },
]


def main():
    schemas = [tool_schema(desc) for desc in TOOL_DESCRIPTORS]

    # Validate each schema against JSON Schema Draft-7
    try:
        import jsonschema

        # Meta-schema for validating our output schemas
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
    except ImportError:
        # jsonschema not available; skip validation
        pass

    output = json.dumps(schemas, indent=2)
    print(output)

    with open("tool_schemas.json", "w") as f:
        f.write(output)

    unsupported_type_result = {"raised": False, "exception_type": None}
    try:
        tool_schema({
            "name": "bad_tool",
            "description": "A tool with an unsupported type.",
            "parameters": [
                {
                    "name": "x",
                    "type": "uuid",
                    "description": "An unsupported type.",
                }
            ],
        })
    except (KeyError, ValueError) as exc:
        unsupported_type_result = {
            "raised": True,
            "exception_type": type(exc).__name__,
        }

    with open("unsupported_type_check.json", "w") as f:
        json.dump(unsupported_type_result, f, indent=2)


if __name__ == "__main__":
    main()
