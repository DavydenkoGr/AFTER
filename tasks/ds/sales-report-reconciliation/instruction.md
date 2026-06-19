# Sales Report Cross-Format Reconciliation

## Problem Statement

You are given two in-memory representations of the same 10 monthly sales records:

1. **Left source** (`crm_data`): A list of dicts simulating a CSV export from a CRM system. Revenue values may include currency symbols (`$`), thousands separators (`,`), or parentheses for negatives. Dates may be in `MM/DD/YYYY` format. Rep names may have inconsistent casing or extra whitespace. Unicode characters may appear in text fields.

2. **Right source** (`excel_data`): A list of dicts simulating an Excel summary. Revenue values may be formatted differently (e.g., plain floats or differently formatted strings). Dates may be in `YYYY-MM-DD` or other formats. Rep names may differ in casing, spacing, or Unicode normalization.

Both sources share a common `record_id` field (integer 1–10).

## Your Task

Write a Python script (`solution.py`) that:

1. **Constructs** the two data sources inline (no input files needed). Inject deliberate mismatches in at least 4 records across the fields `revenue`, `close_date`, `rep_name`, and `region`.

2. **Normalizes** both sides before comparison:
   - Money fields: strip currency symbols and formatting characters, then represent as exact decimal values for comparison.
   - Date fields: parse to ISO 8601 date format (`YYYY-MM-DD`) regardless of input format.
   - Text fields (`rep_name`, `region`): apply Unicode NFKC normalization and collapse all runs of whitespace to a single space, then strip leading/trailing whitespace.

3. **Joins** the two sources on `record_id` and compares the four fields (`revenue`, `close_date`, `rep_name`, `region`) field by field.

4. **Emits a diff ledger** as a JSON file named `diff_ledger.json`. Each entry in the ledger must be a JSON object with exactly these keys:
   - `record_id` — integer
   - `field` — string name of the differing field
   - `left_value` — normalized value from the left (CRM) source, as a string
   - `right_value` — normalized value from the right (Excel) source, as a string
   - `difference` — a human-readable string describing the mismatch
   - `left_source` — a string identifying the left source location (e.g., `"crm:row:<N>"`)
   - `right_source` — a string identifying the right source location (e.g., `"excel:row:<N>"`)

5. **Emits a clean records file** named `clean_records.json` containing a list of `record_id` integers for which all four fields matched after normalization.

## Output Files

| File | Format | Contents |
|---|---|---|
| `diff_ledger.json` | JSON array | One object per field-level mismatch, schema as above |
| `clean_records.json` | JSON array | List of integer `record_id` values with zero mismatches |

## Constraints

- The two data sources must be constructed entirely inline in `solution.py` (no external files).
- Exactly 10 records (record_id 1 through 10) must exist in both sources.
- At least 4 distinct records must have at least one injected mismatch (covering all four fields across those records).
- Records with zero field mismatches must appear in `clean_records.json` and must NOT appear in `diff_ledger.json`.
- Records with mismatches must appear in `diff_ledger.json` and must NOT appear in `clean_records.json`.
- All values in the ledger must be the **normalized** forms, not the raw input strings.
- The `difference` field must be non-empty for every ledger entry.
- `left_source` and `right_source` must be non-empty strings for every ledger entry.
- All JSON must be valid and use native Python types (no numpy scalars).
