# Invoice Cross-Format Reconciliation

## Problem Statement

You are given two pandas DataFrames — `left_df` and `right_df` — each representing invoice records exported from different systems. Your task is to implement a `reconcile_invoices(left_df, right_df)` function that identifies field-level discrepancies between the two sources and returns a structured list of diff records.

The function must be implemented in `solution.py`. In addition to defining the function, `solution.py` must also run a demonstration: load the two provided CSV files (`environment/data/left_invoices.csv` and `environment/data/right_invoices.csv`), call `reconcile_invoices`, and write the resulting diff records to `diffs.json`.

## Input Format

Each DataFrame (and corresponding CSV) has these columns:

| Column | Description |
|---|---|
| `invoice_id` | String identifier, may have inconsistent casing or surrounding whitespace |
| `amount` | Numeric value, may include currency symbols (`$`, `€`, `£`), commas as thousands separators, or parentheses indicating negative values |
| `due_date` | Date string in various formats (e.g. `2024-03-15`, `03/15/2024`, `March 15 2024`, `15-Mar-2024`) |
| `vendor_name` | Free-text string, may have inconsistent Unicode, extra whitespace, or mixed case |

The two DataFrames are joined on `invoice_id` (after normalization). Records present in only one source are ignored — only matched records are compared.

## Output Format

The function returns a Python list of dicts. Each dict represents one field-level mismatch and has exactly these keys:

| Key | Type | Description |
|---|---|---|
| `record_id` | str | The normalized invoice ID |
| `field` | str | The field name where the mismatch occurred (`amount`, `due_date`, or `vendor_name`) |
| `left_value` | str | The normalized value from the left source |
| `right_value` | str | The normalized value from the right source |
| `difference` | str | A human-readable description of the discrepancy |

The `diffs.json` file must be a JSON array of these dicts, sorted first by `record_id` ascending, then by `field` ascending.

## Normalization Rules

Before comparing any field, apply the following normalization:

- **invoice_id**: Remove leading/trailing whitespace; convert to lowercase.
- **due_date**: Parse the date string (handling multiple formats) and represent it as an ISO 8601 date string (`YYYY-MM-DD`). Treat unparseable dates as the string `"INVALID"`.
- **amount**: Strip any currency symbols and commas; treat parenthesized values as negative; cast to `Decimal` for exact arithmetic comparison. Represent the normalized value as a plain decimal string (e.g. `"1234.56"` or `"-500.00"`).
- **vendor_name**: Apply Unicode NFKC normalization; collapse all runs of whitespace (including tabs and newlines) to a single space; strip leading/trailing whitespace.

Two field values are considered **matching** if and only if their normalized forms are equal. Only mismatches produce diff records.

## Constraints

- The `invoice_id` field is the join key; it is not itself compared as a field (it is always equal after normalization for joined rows).
- If a normalized `amount` cannot be converted to `Decimal`, represent it as the string `"INVALID"`.
- The `difference` field must be a non-empty string describing what differs (e.g. `"amount mismatch: 1000.00 vs 999.99"`, `"due_date mismatch: 2024-03-01 vs 2024-03-02"`, `"vendor_name mismatch: acme corp vs acme corporation"`).
- Output list must be sorted by `record_id` ascending, then `field` ascending.
- All values in the output dicts must be native Python strings (not numpy or Decimal types).
