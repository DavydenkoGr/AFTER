#!/usr/bin/env python3
"""Fix a buggy pyproject.toml and write the corrected version."""

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        raise ImportError("Need tomllib (Python 3.11+) or tomli installed")

try:
    import tomli_w
except ImportError:
    raise ImportError("Need tomli-w installed: pip install tomli-w")

# Read the buggy file
with open('../environment/data/pyproject.toml', 'rb') as f:
    parsed = tomllib.load(f)

# The file has three bugs:
# 1. tool.mypy is missing strict=true (was overridden by duplicate section)
# 2. tool.pytest uses dotted keys under [tool.pytest] instead of [tool.pytest.ini_options]
#    - this actually parses correctly into nested structure, so no fix needed for parsing
# 3. [scripts] is a plain table (only one entry) instead of [[scripts]] array-of-tables
#    with two entries

# Fix Bug 2: Add strict=true back to mypy
parsed['tool']['mypy']['strict'] = True

# Fix Bug 1: tool.pytest.ini_options should already be correct from dotted keys
# Verify it parsed correctly
assert 'ini_options' in parsed['tool']['pytest'], (
    f"Expected ini_options in tool.pytest, got: {parsed['tool']['pytest']}"
)

# Fix Bug 3: scripts should be a list of 2 entries
# Currently it's a dict with only the first entry (etl-run)
# We need to convert it to a list with both entries
current_scripts = parsed['scripts']
if isinstance(current_scripts, dict):
    # It's a plain table - only has one entry
    # We need to add the second entry and make it a list
    parsed['scripts'] = [
        {'name': 'etl-run', 'command': 'etl_pipeline.cli:main'},
        {'name': 'etl-validate', 'command': 'etl_pipeline.validate:run'},
    ]
elif isinstance(current_scripts, list):
    # Already a list, ensure both entries are present
    if len(current_scripts) < 2:
        parsed['scripts'] = [
            {'name': 'etl-run', 'command': 'etl_pipeline.cli:main'},
            {'name': 'etl-validate', 'command': 'etl_pipeline.validate:run'},
        ]

# Build the final correct structure
correct = {
    'build-system': parsed['build-system'],
    'project': parsed['project'],
    'tool': {
        'ruff': parsed['tool']['ruff'],
        'mypy': {
            'strict': True,
            'python_version': parsed['tool']['mypy']['python_version'],
        },
        'pytest': {
            'ini_options': {
                'testpaths': parsed['tool']['pytest']['ini_options']['testpaths'],
                'addopts': parsed['tool']['pytest']['ini_options']['addopts'],
            }
        },
    },
    'scripts': parsed['scripts'],
}

# Serialize with tomli-w
output_bytes = tomli_w.dumps(correct)

# Write the fixed file
with open('pyproject_fixed.toml', 'wb') as f:
    f.write(output_bytes.encode('utf-8'))

# Round-trip verification
with open('pyproject_fixed.toml', 'rb') as f:
    verified = tomllib.load(f)

assert verified['build-system']['requires'] == ['setuptools>=68', 'wheel']
assert verified['build-system']['build-backend'] == 'setuptools.backends.legacy:build'
assert verified['project']['name'] == 'etl-pipeline'
assert verified['project']['version'] == '2.1.0'
assert len(verified['project']['dependencies']) == 4
assert verified['tool']['mypy']['strict'] is True
assert verified['tool']['mypy']['python_version'] == '3.10'
assert verified['tool']['ruff']['line-length'] == 100
assert verified['tool']['pytest']['ini_options']['testpaths'] == ['tests']
assert isinstance(verified['scripts'], list)
assert len(verified['scripts']) == 2
assert verified['scripts'][0]['name'] == 'etl-run'
assert verified['scripts'][1]['name'] == 'etl-validate'

print('pyproject_fixed.toml written and verified successfully.')
