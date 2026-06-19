# Audit Spreadsheet Formulas from a Configured Specification

## Problem Statement

You are given an infrastructure audit workbook and a JSON specification that
defines the expected formulas for selected cells. Build a deterministic
formula-audit tool that reads the workbook, applies the configured formula
specification, and writes a JSON report.

Your task is to:

1. Load `environment/data/audit.xlsx`.
2. Load `environment/data/spec.json`.
3. Extract every formula from every worksheet in the workbook.
4. Compare each configured expected pattern against the corresponding cell
   formula using a full regular-expression match.
5. Write `audit_report.json` with summary counts and detailed failures.

## Input Format

### `environment/data/audit.xlsx`

An Excel workbook containing one or more worksheets. Some cells contain formulas
starting with `=`.

### `environment/data/spec.json`

A JSON file with this structure:

```json
{
  "specs": [
    {
      "sheet": "Sheet1",
      "cell": "A1",
      "expected_pattern": "=\\d+\\+\\d+"
    }
  ]
}
```

Each spec entry contains:

- `sheet` — worksheet name
- `cell` — cell address, such as `A1`
- `expected_pattern` — regex pattern that must match the complete formula

## Output Format

Write `audit_report.json`:

```json
{
  "summary": {
    "total_audited": 10,
    "passed": 8,
    "failed": 2
  },
  "failures": [
    {
      "sheet": "Sheet1",
      "cell": "C1",
      "expected_pattern": "=A\\d+\\*B\\d+",
      "actual_formula": "=A1+B1"
    }
  ]
}
```

If a configured cell is absent or does not contain a formula, record a failure
with `actual_formula: null`.

## Constraints

- Use `re.fullmatch` semantics for formula patterns.
- Audit every entry in `environment/data/spec.json`.
- `summary.total_audited` must equal the number of spec entries.
- `summary.passed + summary.failed` must equal `summary.total_audited`.
- The failures list length must equal `summary.failed`.
- The report must be deterministic and valid JSON.
- Formula mismatches are audit findings, not execution failures; still write
  the complete report.
