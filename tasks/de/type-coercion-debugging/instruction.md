# Investigate and Fix a Type Coercion Bug via Test-Driven Debugging

## Problem Statement

A temperature converter module accepts multiple input types (int, float, str) but silently coerces invalid types, causing downstream failures. Your task is to:

1. **Design a comprehensive test suite** that exposes type-handling gaps using parametrized and property-based tests
2. **Reproduce failures** by running the test suite against the buggy code
3. **Minimize and isolate** the exact conversion step where type validation is missing
4. **Patch the code** to enforce explicit type checking and validation
5. **Verify** that the fix resolves all new tests and does not break existing tests

## Input Files

- `environment/data/converter.py` — A temperature converter module with type coercion bugs
- `environment/data/tests_partial.py` — Partial test suite (incomplete coverage)

## Output Files

- `converter.py` — Patched version with type validation added
- `test_converter.py` — Comprehensive pytest suite covering the new validation behavior
- `test_report.txt` — Summary of test results (test count, pass/fail, coverage)
- `patch_summary.txt` — Description of the bug, root cause, and fix applied

## Constraints

- Input types must be validated before coercion (int, float, str are valid; others raise TypeError)
- String inputs must be parseable as floats; invalid strings raise ValueError
- Conversion functions must never silently accept or mishandle invalid types
- All existing tests must continue to pass
- Round-trip properties must hold: `celsius_to_fahrenheit(fahrenheit_to_celsius(x)) ≈ x` for valid inputs
- The solution must include at least 15 distinct test cases covering:
  - Valid type combinations (int, float, str)
  - Invalid types (list, dict, None, custom objects)
  - Boundary values (0, negative, very large)
  - String parsing edge cases (whitespace, invalid formats)
  - Round-trip invariants

## Observable Contract

The converter module exports:
- `celsius_to_fahrenheit(celsius)` → float
- `fahrenheit_to_celsius(fahrenheit)` → float
- `kelvin_to_celsius(kelvin)` → float
- `celsius_to_kelvin(celsius)` → float

Each function must:
- Accept int, float, or str (numeric string)
- Raise TypeError if input is not one of the above types
- Raise ValueError if str input is not a valid number
- Return a float result
- Never silently coerce invalid types
