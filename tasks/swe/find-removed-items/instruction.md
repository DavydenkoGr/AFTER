# Change-Detection Diff: Find Removed Items

## Problem Statement

Implement a function `find_removed_items(old_records, new_records)` that identifies records present in an old dataset but absent from a new dataset. This is a classic change-detection pattern used in data pipelines to detect deletions between two snapshots.

Your implementation must use an embedded, in-memory analytical database (no external server required) and must use SQL set operations to compute the difference.

## Function Contract

```python
def find_removed_items(old_records: list[dict], new_records: list[dict]) -> list[dict]:
    ...
```

- **`old_records`**: A list of dictionaries representing the previous snapshot of records.
- **`new_records`**: A list of dictionaries representing the current snapshot of records.
- **Returns**: A list of dictionaries containing every record that appears in `old_records` but does **not** appear in `new_records`. Order of returned records is not guaranteed.

## Input Format

Both `old_records` and `new_records` are lists of flat dictionaries with the same schema. Each dictionary has the following keys:

| Key | Type | Description |
|---|---|---|
| `id` | int | Unique record identifier |
| `name` | str | Human-readable label |
| `value` | float | Numeric measurement |

## Output Format

Return a list of dicts. Each dict must have the keys `id`, `name`, and `value`. The result contains exactly the records present in `old_records` but not in `new_records`, using full-row equality (all three fields must match for a row to be considered "the same").

## Constraints

- Either list may be empty.
- Records are compared by all fields together (not just `id`).
- Duplicate rows in `old_records` that are absent from `new_records` should appear **once** in the result (set semantics — deduplication is expected).
- The solution must use SQL set operations for the difference computation.
- The solution must write its results to a file named `removed_items.json` as a JSON array of objects.

## Standalone Script Behaviour

When run as a standalone script (`python solution.py`), the script should:

1. Define a sample `old_records` and `new_records` (at least 5 records each, with some overlap and some removals).
2. Call `find_removed_items` with those samples.
3. Write the result to `removed_items.json`.
4. Print the number of removed items found to `removed_items_summary.txt` in the format: `Removed items: N`

## Evaluation Output Contract

For benchmark verification, the textual result described above must be persisted as `removed_items_summary.txt`. The solution may also print the same text for interactive use, but pytest must verify the durable file artifact.
