#!/usr/bin/env python3
"""Tests for the pyproject.toml fix solution."""

from pathlib import Path

try:
    import tomllib
except ImportError:
    import tomli as tomllib

import pytest


@pytest.fixture(scope='module')
def fixed_data():
    """Parse the fixed TOML file."""
    with open('output/pyproject_fixed.toml', 'rb') as f:
        return tomllib.load(f)


def test_output_file_exists():
    """The fixed file must exist."""
    assert Path('output/pyproject_fixed.toml').exists(), "pyproject_fixed.toml not found"


def test_output_file_is_valid_toml():
    """The fixed file must be valid TOML."""
    with open('output/pyproject_fixed.toml', 'rb') as f:
        data = tomllib.load(f)
    assert isinstance(data, dict)


def test_top_level_keys(fixed_data):
    """Top-level keys must be exactly the expected set."""
    expected = {'build-system', 'project', 'tool', 'scripts'}
    assert set(fixed_data.keys()) == expected


def test_build_system_requires(fixed_data):
    """build-system.requires must be exactly ['setuptools>=68', 'wheel']."""
    requires = fixed_data['build-system']['requires']
    assert requires == ['setuptools>=68', 'wheel']


def test_build_system_backend(fixed_data):
    """build-system.build-backend must be the correct string."""
    backend = fixed_data['build-system']['build-backend']
    assert backend == 'setuptools.backends.legacy:build'


def test_project_name(fixed_data):
    """project.name must be 'etl-pipeline'."""
    assert fixed_data['project']['name'] == 'etl-pipeline'


def test_project_version(fixed_data):
    """project.version must be '2.1.0'."""
    assert fixed_data['project']['version'] == '2.1.0'


def test_project_description(fixed_data):
    """project.description must match."""
    assert fixed_data['project']['description'] == 'Internal ETL library for data pipelines'


def test_project_requires_python(fixed_data):
    """project.requires-python must be '>=3.10'."""
    assert fixed_data['project']['requires-python'] == '>=3.10'


def test_project_dependencies_count(fixed_data):
    """project.dependencies must have exactly 4 entries."""
    deps = fixed_data['project']['dependencies']
    assert len(deps) == 4


def test_project_dependencies_content(fixed_data):
    """project.dependencies must contain the correct packages."""
    deps = fixed_data['project']['dependencies']
    assert 'pandas>=2.0' in deps
    assert 'sqlalchemy>=2.0' in deps
    assert 'pydantic>=2.0' in deps
    assert 'httpx>=0.24' in deps


def test_optional_dependencies_keys(fixed_data):
    """project.optional-dependencies must have exactly 'dev' and 'docs'."""
    opt = fixed_data['project']['optional-dependencies']
    assert set(opt.keys()) == {'dev', 'docs'}


def test_optional_dependencies_dev(fixed_data):
    """project.optional-dependencies.dev must contain pytest, ruff, mypy."""
    dev = fixed_data['project']['optional-dependencies']['dev']
    assert 'pytest>=7' in dev
    assert 'ruff' in dev
    assert 'mypy' in dev


def test_optional_dependencies_docs(fixed_data):
    """project.optional-dependencies.docs must contain sphinx and furo."""
    docs = fixed_data['project']['optional-dependencies']['docs']
    assert 'sphinx' in docs
    assert 'furo' in docs


def test_tool_keys(fixed_data):
    """tool section must have exactly ruff, mypy, pytest."""
    assert set(fixed_data['tool'].keys()) == {'ruff', 'mypy', 'pytest'}


def test_tool_ruff_line_length(fixed_data):
    """tool.ruff.line-length must be 100."""
    assert fixed_data['tool']['ruff']['line-length'] == 100


def test_tool_ruff_select(fixed_data):
    """tool.ruff.select must be ['E', 'F', 'I', 'UP']."""
    assert fixed_data['tool']['ruff']['select'] == ['E', 'F', 'I', 'UP']


def test_tool_mypy_strict_true(fixed_data):
    """tool.mypy.strict must be True (bug fix: duplicate section dropped it)."""
    assert fixed_data['tool']['mypy']['strict'] is True


def test_tool_mypy_python_version(fixed_data):
    """tool.mypy.python_version must be '3.10'."""
    assert fixed_data['tool']['mypy']['python_version'] == '3.10'


def test_tool_pytest_ini_options_is_dict(fixed_data):
    """tool.pytest.ini_options must be a dict."""
    ini = fixed_data['tool']['pytest']['ini_options']
    assert isinstance(ini, dict)


def test_tool_pytest_testpaths(fixed_data):
    """tool.pytest.ini_options.testpaths must be ['tests']."""
    testpaths = fixed_data['tool']['pytest']['ini_options']['testpaths']
    assert testpaths == ['tests']


def test_tool_pytest_addopts(fixed_data):
    """tool.pytest.ini_options.addopts must be '-v --tb=short'."""
    addopts = fixed_data['tool']['pytest']['ini_options']['addopts']
    assert addopts == '-v --tb=short'


def test_scripts_is_list(fixed_data):
    """scripts must be a list (array-of-tables), not a dict."""
    assert isinstance(fixed_data['scripts'], list), (
        f"Expected list, got {type(fixed_data['scripts'])}"
    )


def test_scripts_count(fixed_data):
    """scripts must have exactly 2 entries."""
    assert len(fixed_data['scripts']) == 2


def test_scripts_first_entry(fixed_data):
    """First scripts entry must be etl-run."""
    entry = fixed_data['scripts'][0]
    assert entry['name'] == 'etl-run'
    assert entry['command'] == 'etl_pipeline.cli:main'


def test_scripts_second_entry(fixed_data):
    """Second scripts entry must be etl-validate."""
    entry = fixed_data['scripts'][1]
    assert entry['name'] == 'etl-validate'
    assert entry['command'] == 'etl_pipeline.validate:run'


def test_build_backend_is_literal_string(fixed_data):
    """The build-backend string must not be expanded (stays literal)."""
    backend = fixed_data['build-system']['build-backend']
    # Must contain the colon separator as a literal string
    assert ':' in backend
    assert backend == 'setuptools.backends.legacy:build'
