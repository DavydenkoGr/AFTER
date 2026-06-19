# User Registration Payload Validator

## Problem Statement

You are building an input guard for a user registration REST endpoint. Implement a function `validate_registrations(records: list[dict]) -> dict` that validates incoming registration payloads and returns a structured result separating accepted records from rejected ones.

## Input Format

The function receives a list of dictionaries. Each dictionary represents one registration attempt and may contain these fields:

- `user_id` — should be a positive integer, must be unique across all records in the batch
- `age` — should be an integer in the range 18 to 120 (inclusive)
- `role` — should be one of the allowed string values: `"admin"`, `"user"`, `"moderator"`
- `email` — should be a non-null, non-empty string

Any field may be missing, null, or of the wrong type in the incoming payload.

## Output Format

Return a dict with exactly two keys:

- `"accepted"` — a list of the original record dicts that passed all validations
- `"rejected"` — a list of dicts, each containing:
  - all original fields from the source record
  - a `"violations"` key whose value is a list of violation dicts

Each violation dict must contain:
- `"row_index"` — the 0-based position of the record in the original input list (native Python `int`)
- `"column"` — the field name that failed (native Python `str`)
- `"check"` — a string describing which check failed (native Python `str`)
- `"value"` — the offending value, as a native Python scalar or `None`

A record with **multiple** field violations must appear **once** in `rejected` with **all** its violations listed.

Duplicate `user_id` values: the **first** occurrence is treated as the original; every subsequent occurrence with the same `user_id` receives a uniqueness violation.

## Constraints

- All values in violation dicts must be native Python types (no numpy scalars). `json.dumps` on the entire return value must succeed without a custom encoder.
- A record is accepted only if it has zero violations.
- The order of `accepted` and `rejected` lists must match the original input order (skipping records that belong to the other category).
- The function must be importable from `solution.py` and also runnable as a script: when run as `__main__`, read the provided `environment/data/registrations.json` input file, call `validate_registrations`, and write the result to `validation_result.json`.

## Example

Given input:
```json
[
  {"user_id": 1, "age": 25, "role": "admin", "email": "alice@example.com"},
  {"user_id": 2, "age": 15, "role": "user",  "email": "bob@example.com"},
  {"user_id": 1, "age": 30, "role": "user",  "email": "carol@example.com"}
]
```

Record 0 is accepted. Record 1 is rejected (age 15 < 18). Record 2 is rejected (duplicate user_id 1).
