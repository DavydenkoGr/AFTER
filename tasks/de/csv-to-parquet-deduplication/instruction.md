# CSV-to-Parquet Deduplication Pipeline

## Problem Statement

Build a module `solution.py` that implements a function `deduplicate_events(input_csv, output_parquet)` and a CLI entry point. The pipeline reads raw CSV event data, removes duplicate rows based on a composite key of `(user_id, event_ts)`, and writes the cleaned data to a Parquet file.

## Behaviour Contract

1. **Deduplication rule**: When multiple rows share the same `(user_id, event_ts)` pair, keep only the **first occurrence** (by row order in the CSV) and discard the rest.
2. **Schema**: The output Parquet file must preserve all columns present in the input CSV. The required columns are:
   - `user_id` (integer)
   - `event_ts` (string, ISO-8601 datetime)
   - `event_type` (string)
   - `value` (float)
3. **Empty input**: If the CSV contains only a header row (zero data rows), the output Parquet must be a valid file with zero rows and the correct schema.
4. **All duplicates**: If every data row is a duplicate of the first row, the output Parquet must contain exactly one row.
5. **No duplicates**: If all rows have unique `(user_id, event_ts)` pairs, all rows are retained.

## CLI Interface

When run as a script, `solution.py` must accept two positional command-line arguments:

```
python solution.py <input_csv> <output_parquet>
```

It reads `<input_csv>`, deduplicates, and writes the result to `<output_parquet>`.

## Input Format

A UTF-8 CSV file with a header row and the columns: `user_id`, `event_ts`, `event_type`, `value`.

Example:
```
user_id,event_ts,event_type,value
1,2024-01-01T10:00:00,click,1.5
2,2024-01-01T10:01:00,view,2.0
1,2024-01-01T10:00:00,click,1.5
```

## Output Format

A valid Parquet file at the specified path. The file must be readable by a standard Parquet reader and contain the deduplicated rows with the correct schema.

## Constraints

- The input CSV always has the four columns listed above.
- Row order in the output must match the order of first occurrences in the input.
- The solution must handle files with up to 100,000 rows efficiently.
- No external network calls are permitted.
