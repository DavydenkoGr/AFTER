# Clinical Trial Data Quality Gate

## Problem Statement

You are given a synthetic clinical trial dataset (constructed in-code — no input files are needed). The dataset contains records with the following columns:

| Column | Type | Valid Range / Values |
|---|---|---|
| `patient_id` | integer | > 0, must be unique across all rows |
| `age` | integer | 18 – 85 (inclusive) |
| `dosage_mg` | float | 0.5 – 100.0 (inclusive) |
| `response_score` | float | 0.0 – 10.0 (inclusive) |
| `treatment_arm` | string | one of `"placebo"`, `"low_dose"`, `"high_dose"` |
| `visit_date` | string | not null |

Deliberate violations are injected into the dataset: out-of-range numeric values, invalid enum values, a null visit_date, and a duplicate patient_id.

## What to Build

1. **Construct** the synthetic DataFrame with exactly the violations described above.
2. **Validate** every row against the schema rules listed in the table. Collect all per-row, per-check failures individually — a single row with three failing checks must produce three separate violation records.
3. **Run a separate uniqueness pass** for `patient_id` duplicates (rows after the first occurrence are violations).
4. **Write `violations.json`** — a JSON array where each element is an object with keys:
   - `row_index` — 0-based integer position in the original DataFrame
   - `column` — name of the column that failed
   - `check` — name of the check that failed
   - `value` — the offending value (native Python type, not a numpy scalar)
5. **Write `clean_data.csv`** — the subset of rows that have zero violations, preserving original column order.

## Output Files

| File | Description |
|---|---|
| `violations.json` | JSON array of violation objects (see above) |
| `clean_data.csv` | CSV of rows with no violations, index not written |

## Constraints

- All values in `violations.json` must be native Python types (int, float, str, or null) — no numpy scalar types.
- The clean dataset must contain **only** rows that have zero violations.
- Each failed check on a row counts as a separate entry in `violations.json`.
- The uniqueness check for `patient_id` must be a separate pass from the per-column range/type/enum checks.
- `violations.json` must be valid, parseable JSON.
- The solution must produce deterministic output (use a fixed random seed if any randomness is involved).
