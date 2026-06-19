#!/usr/bin/env python3
"""Generate a buggy pyproject.toml for the ETL pipeline task."""
import os
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

# The file has three deliberate bugs:
# 1. Dotted-key conflict: [tool.pytest.ini_options] is written as a dotted key
#    under [tool.pytest], causing a conflict with the table header.
# 2. Duplicate tool section: [tool.mypy] appears twice; second one wins,
#    dropping 'strict = true'. Simulated by only having the second (incomplete)
#    mypy section present.
# 3. Array-of-tables: [[scripts]] entries are written as [scripts] (plain table),
#    so only the last one survives instead of building a list.

content = '''
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.backends.legacy:build"

[project]
name = "etl-pipeline"
version = "2.1.0"
description = "Internal ETL library for data pipelines"
requires-python = ">=3.10"
dependencies = [
    "pandas>=2.0",
    "sqlalchemy>=2.0",
    "pydantic>=2.0",
    "httpx>=0.24",
]

[project.optional-dependencies]
dev = ["pytest>=7", "ruff", "mypy"]
docs = ["sphinx", "furo"]

[tool.ruff]
line-length = 100
select = ["E", "F", "I", "UP"]

# BUG 2: The first [tool.mypy] with strict = true was overridden by a second
# [tool.mypy] entry that only has python_version, dropping strict = true.
# Result: strict is missing (should be true)
[tool.mypy]
python_version = "3.10"

# BUG 1: [tool.pytest] followed by dotted key ini_options.testpaths conflicts
# with what should be [tool.pytest.ini_options] as a proper subtable
[tool.pytest]
ini_options.testpaths = ["tests"]
ini_options.addopts = "-v --tb=short"

# BUG 3: These should be [[scripts]] (array-of-tables) but are written as
# [scripts], so only the second entry survives
[scripts]
name = "etl-run"
command = "etl_pipeline.cli:main"
'''

# Write the buggy file to environment/data/
with open(_ENV_DATA / 'pyproject.toml', 'w') as f:
    f.write(content)

print('Created: environment/data/pyproject.toml')
