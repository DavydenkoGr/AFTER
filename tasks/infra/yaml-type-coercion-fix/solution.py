#!/usr/bin/env python3
"""YAML Config Type Coercion Bug Detector and Fixer.

This solution:
1. Loads the original YAML config and detects type mismatches
2. Identifies which fields are being coerced incorrectly
3. Patches the YAML by quoting ambiguous scalars
4. Validates the fixed config against type expectations
5. Generates a verification report
"""

import yaml
import json
import sys
from pathlib import Path
from typing import Any, Dict, Tuple, List

# Script-relative paths for reading inputs
ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / 'environment' / 'data'
CONFIG_PATH = INPUT_DIR / 'config.yaml'
TEST_PATH = INPUT_DIR / 'test_config_types.py'
APP_PATH = INPUT_DIR / 'app.py'


def load_config_raw(path: Path) -> Dict[str, Any]:
    """Load YAML config without type validation."""
    with open(path) as f:
        return yaml.safe_load(f) or {}


def detect_type_issues(config: Dict[str, Any]) -> Dict[str, Tuple[type, type]]:
    """Detect fields with wrong types by comparing against expected types.

    Returns dict mapping field name to (actual_type, expected_type).
    """
    issues = {}

    # Define expected types based on field names and values
    expected_types = {
        'app_name': str,
        'version': str,  # Should be string, not float
        'enabled': str,  # Should be string, not bool
        'debug_mode': str,  # Should be string, not bool
        'feature_flag_on': str,  # Should be string, not bool
        'feature_flag_off': str,  # Should be string, not bool
        'status': str,  # Should be string, not None
        'empty_string': str,
        'country_code': str,  # Should be string, not bool
        'port': int,
        'timeout': float,
        'retry_count': int,
        'api_key': str,
        'features': list,
    }

    for field, expected_type in expected_types.items():
        if field in config:
            actual_type = type(config[field])
            if actual_type != expected_type:
                issues[field] = (actual_type, expected_type)

    return issues


def read_yaml_raw(path: Path) -> str:
    """Read raw YAML file content."""
    with open(path) as f:
        return f.read()


def patch_yaml_content(content: str, issues: Dict[str, Tuple[type, type]]) -> str:
    """Patch YAML content by quoting ambiguous scalars.

    Identifies fields that need quoting and updates the YAML string.
    """
    lines = content.split('\n')
    patched_lines = []

    # Fields that should be quoted as strings
    fields_to_quote = {
        'version',  # 1.10 -> "1.10"
        'enabled',  # yes -> "yes"
        'debug_mode',  # no -> "no"
        'feature_flag_on',  # on -> "on"
        'feature_flag_off',  # off -> "off"
        'status',  # null -> "null"
        'country_code',  # NO -> "NO"
    }

    for line in lines:
        patched = False
        # Check each field that needs quoting
        for field in fields_to_quote:
            if line.strip().startswith(field + ':'):
                # Extract the value part
                parts = line.split(':', 1)
                if len(parts) == 2:
                    indent = len(line) - len(line.lstrip())
                    value_part = parts[1].strip()

                    # Skip if already quoted
                    if not (value_part.startswith('"') or value_part.startswith("'")):
                        # Quote the value
                        patched_line = ' ' * indent + field + ': "' + value_part + '"'
                        patched_lines.append(patched_line)
                        patched = True
                        break

        if not patched:
            patched_lines.append(line)

    return '\n'.join(patched_lines)


def validate_fixed_config(config: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Validate that the fixed config has correct types.

    Returns (all_valid, list_of_errors).
    """
    errors = []

    # Type checks
    checks = [
        ('app_name', str),
        ('version', str),
        ('enabled', str),
        ('debug_mode', str),
        ('feature_flag_on', str),
        ('feature_flag_off', str),
        ('status', str),
        ('empty_string', str),
        ('country_code', str),
        ('port', int),
        ('timeout', float),
        ('retry_count', int),
        ('api_key', str),
        ('features', list),
    ]

    for field, expected_type in checks:
        if field in config:
            actual_type = type(config[field])
            if actual_type != expected_type:
                errors.append(f"{field}: expected {expected_type.__name__}, got {actual_type.__name__}")
            elif field == 'features' and isinstance(config[field], list):
                for i, item in enumerate(config[field]):
                    if not isinstance(item, str):
                        errors.append(f"features[{i}]: expected str, got {type(item).__name__}")

    return len(errors) == 0, errors


def main():
    """Main solution workflow."""

    # Phase 1-2: Reproduce and minimize - load original config
    print("[Phase 1-2] Loading original config and detecting type issues...")
    original_config = load_config_raw(CONFIG_PATH)
    issues = detect_type_issues(original_config)

    print(f"Found {len(issues)} type issues:")
    for field, (actual, expected) in issues.items():
        print(f"  {field}: {actual.__name__} -> {expected.__name__}")

    # Phase 3: Hypothesize - YAML coercion is the root cause
    print("\n[Phase 3] Root cause: YAML implicit type coercion")
    print("  - Bare 'yes'/'no'/'on'/'off' parsed as booleans")
    print("  - Bare 'null' parsed as None")
    print("  - Version strings like '1.10' parsed as floats")
    print("  - Country codes like 'NO' parsed as booleans")

    # Phase 4: Patch the root cause - quote ambiguous scalars
    print("\n[Phase 4] Patching YAML by quoting ambiguous scalars...")
    raw_yaml = read_yaml_raw(CONFIG_PATH)
    patched_yaml = patch_yaml_content(raw_yaml, issues)

    # Write patched config
    output_config_path = Path('config.yaml')
    with open(output_config_path, 'w') as f:
        f.write(patched_yaml)
    print(f"Wrote patched config to {output_config_path}")

    # Phase 5: Verify the fix
    print("\n[Phase 5] Verifying the fix...")
    fixed_config = load_config_raw(output_config_path)
    all_valid, validation_errors = validate_fixed_config(fixed_config)

    if all_valid:
        print("✓ All type checks passed!")
    else:
        print("✗ Type validation failed:")
        for error in validation_errors:
            print(f"  {error}")
        sys.exit(1)

    # Generate test results summary
    print("\n[Output] Generating verification report...")
    test_results = []
    details = {}

    for field, (actual, expected) in issues.items():
        test_results.append(f"{field}: {actual.__name__} -> {expected.__name__}")
        details[field] = {
            'original_type': actual.__name__,
            'fixed_type': expected.__name__,
            'yaml_fix': f'Quoted value to force string interpretation'
        }

    # Write test results
    with open('test_results.txt', 'w') as f:
        f.write('\n'.join(test_results))
    print(f"Wrote test results to test_results.txt")

    # Write verification report
    report = {
        'fixed_fields': list(issues.keys()),
        'type_checks_passed': all_valid,
        'details': details
    }

    with open('verification_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    print(f"Wrote verification report to verification_report.json")

    print("\n[Success] YAML config patched and verified!")


if __name__ == '__main__':
    main()
