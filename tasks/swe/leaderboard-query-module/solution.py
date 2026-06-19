
import atexit as _sb_atexit
import sys as _sb_sys
from pathlib import Path as _sb_Path


class _SbBenchOutputTee:
    def __init__(self, *streams):
        self._streams = streams

    def write(self, data):
        for stream in self._streams:
            stream.write(data)
        return len(data)

    def flush(self):
        for stream in self._streams:
            stream.flush()

    @property
    def encoding(self):
        return getattr(_sb_sys.__stdout__, "encoding", "utf-8")


def _capture_output(artifact_name):
    output_dir = _sb_Path.cwd() if _sb_Path.cwd().name == "output" else _sb_Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    artifact = output_dir / artifact_name
    stream = artifact.open("w", encoding="utf-8")
    _sb_sys.stdout = _SbBenchOutputTee(_sb_sys.stdout, stream)
    _sb_atexit.register(stream.flush)


if __name__ == "__main__":
    _capture_output('rows_written.txt')

import sqlite3
import json


def get_leaderboard(db_path: str, n: int) -> list[dict]:
    """Return the top-n scores per category using a window function."""
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row

    query = """
        WITH ranked AS (
            SELECT
                player,
                category,
                score,
                ROW_NUMBER() OVER (
                    PARTITION BY category
                    ORDER BY score DESC
                ) AS rank
            FROM scores
        )
        SELECT player, category, score, rank
        FROM ranked
        WHERE rank <= ?
        ORDER BY category ASC, rank ASC
    """

    rows = con.execute(query, (n,)).fetchall()
    con.close()

    return [
        {
            "player": row["player"],
            "category": row["category"],
            "score": row["score"],
            "rank": row["rank"],
        }
        for row in rows
    ]


if __name__ == "__main__":
    results = get_leaderboard("../environment/data/scores.db", 3)
    with open("leaderboard.json", "w") as f:
        json.dump(results, f, indent=2)
    print(f"Wrote {len(results)} rows")
