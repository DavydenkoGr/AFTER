# Leaderboard Query Module

## Problem Statement

You are given a SQLite database file (`environment/data/scores.db`) containing a table called `scores` with the following columns:

- `id` INTEGER PRIMARY KEY
- `player` TEXT — player name
- `category` TEXT — game category (e.g. "Puzzle", "Action", "Sports")
- `score` INTEGER — numeric score achieved

Implement a Python module (`solution.py`) that exposes a function:

```
get_leaderboard(db_path, n) -> list[dict]
```

This function must:
1. Connect to the SQLite database at `db_path`.
2. Return the **top-`n` scores per category**, ranked by score descending within each category.
3. Each returned dict must have exactly these keys: `player`, `category`, `score`, `rank`.
4. `rank` is a 1-based integer position within the category (1 = highest score in that category).
5. Ties in score within the same category may be broken arbitrarily, but each row must have a unique rank within its category (i.e., use row-numbering, not dense rank).
6. Results must be ordered by `category` ascending, then `rank` ascending.

Additionally, when `solution.py` is run as a script, it must:
- Call `get_leaderboard('environment/data/scores.db', 3)` and write the results as JSON to `leaderboard.json`.
- Print the number of rows written to `rows_written.txt` (e.g. `Wrote 9 rows`).

## Input

- `environment/data/scores.db`: Provided SQLite database input file.

## Output

- `leaderboard.json`: A JSON array of objects, each with keys `player`, `category`, `score`, `rank`.
- `rows_written.txt`: A single line of the form `Wrote N rows` where N is the number of entries in the JSON array.

## Constraints

- The database will always have at least one row.
- Categories may have fewer than `n` rows; in that case return all rows for that category.
- `n` is a positive integer.
- Do not hardcode category names or player names.
- Use only Python standard library modules (no third-party packages).

## Evaluation Output Contract

For benchmark verification, the textual result described above must be persisted as `rows_written.txt`. The solution may also print the same text for interactive use, but pytest must verify the durable file artifact.
