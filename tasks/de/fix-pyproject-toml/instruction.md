# Fix a pyproject.toml for a Data Pipeline Package

## Problem Statement

You are given a `environment/data/pyproject.toml` file for an internal ETL library that has been corrupted by naive text editing. The file contains three categories of bugs:

1. **Dotted-key vs table-section conflict**: A section uses a dotted key (e.g., `a.b.c = 1`) where a nested table header (e.g., `[a.b]`) was intended, or vice versa, causing the parsed structure to have the wrong shape.
2. **Duplicate tool section**: A `[tool]` subsection key appears twice, with the second occurrence silently overriding the first.
3. **Incorrect array-of-tables entry**: An entry that should be an array-of-tables (`[[...]]`) is written as a plain table (`[...]`), or a value that should be an inline array is malformed.

The file currently **fails to parse** or **parses into the wrong structure**. Your job is to:

1. Read `environment/data/pyproject.toml`.
2. Identify and repair all three bug categories so the file parses into the correct structure.
3. Write the corrected TOML as `pyproject_fixed.toml`.

## Expected Output Structure

After fixing, parsing `pyproject_fixed.toml` must yield a Python dict with **exactly** this top-level shape:

```
{
  "build-system": {
    "requires": ["setuptools>=68", "wheel"],
    "build-backend": "setuptools.backends.legacy:build"
  },
  "project": {
    "name": "etl-pipeline",
    "version": "2.1.0",
    "description": "Internal ETL library for data pipelines",
    "requires-python": ">=3.10",
    "dependencies": ["pandas>=2.0", "sqlalchemy>=2.0", "pydantic>=2.0", "httpx>=0.24"],
    "optional-dependencies": {
      "dev": ["pytest>=7", "ruff", "mypy"],
      "docs": ["sphinx", "furo"]
    }
  },
  "tool": {
    "ruff": {
      "line-length": 100,
      "select": ["E", "F", "I", "UP"]
    },
    "mypy": {
      "strict": true,
      "python_version": "3.10"
    },
    "pytest": {
      "ini_options": {
        "testpaths": ["tests"],
        "addopts": "-v --tb=short"
      }
    }
  },
  "scripts": [
    {"name": "etl-run", "command": "etl_pipeline.cli:main"},
    {"name": "etl-validate", "command": "etl_pipeline.validate:run"}
  ]
}
```

The `scripts` key must be an **array of tables** (list of dicts), not a single dict.

## Constraints

- You must parse TOML using a proper TOML parser (not regex or string manipulation).
- You must write the output using a proper TOML serializer.
- The output file must be named `pyproject_fixed.toml`.
- The `project.optional-dependencies` section must contain exactly two keys: `dev` and `docs`.
- The `tool` section must contain exactly three keys: `ruff`, `mypy`, and `pytest`.
- The `scripts` value must be a list of exactly 2 dicts, each with keys `name` and `command`.
- All string values must remain as literal strings (no variable expansion).
- The `build-system.requires` must be a list of exactly 2 strings.
- `project.dependencies` must be a list of exactly 4 strings.
