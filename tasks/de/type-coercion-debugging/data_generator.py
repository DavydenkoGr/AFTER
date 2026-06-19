#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

#!/usr/bin/env python3
import sys
from pathlib import Path

data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

# Create the buggy converter module
converter_code = '''"""Temperature converter with type coercion bugs."""

def celsius_to_fahrenheit(celsius):
    """Convert Celsius to Fahrenheit. Accepts int, float, or numeric string."""
    # BUG: No type validation; silently coerces invalid types
    c = float(celsius)  # This will fail on invalid types but not validate first
    return c * 9/5 + 32

def fahrenheit_to_celsius(fahrenheit):
    """Convert Fahrenheit to Celsius. Accepts int, float, or numeric string."""
    # BUG: No type validation
    f = float(fahrenheit)
    return (f - 32) * 5/9

def kelvin_to_celsius(kelvin):
    """Convert Kelvin to Celsius. Accepts int, float, or numeric string."""
    # BUG: No type validation
    k = float(kelvin)
    return k - 273.15

def celsius_to_kelvin(celsius):
    """Convert Celsius to Kelvin. Accepts int, float, or numeric string."""
    # BUG: No type validation
    c = float(celsius)
    return c + 273.15
'''

(data_dir / 'converter.py').write_text(converter_code)

# Create partial test file
partial_tests = '''"""Partial test suite for temperature converter."""
import pytest
from converter import (
    celsius_to_fahrenheit,
    fahrenheit_to_celsius,
    kelvin_to_celsius,
    celsius_to_kelvin,
)

def test_celsius_to_fahrenheit_basic():
    """Test basic Celsius to Fahrenheit conversion."""
    assert celsius_to_fahrenheit(0) == 32
    assert celsius_to_fahrenheit(100) == 212

def test_fahrenheit_to_celsius_basic():
    """Test basic Fahrenheit to Celsius conversion."""
    assert fahrenheit_to_celsius(32) == 0
    assert fahrenheit_to_celsius(212) == 100
'''

(data_dir / 'tests_partial.py').write_text(partial_tests)

print(f"Created {data_dir / 'converter.py'}")
print(f"Created {data_dir / 'tests_partial.py'}")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
