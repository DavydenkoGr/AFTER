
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
    _capture_output('removed_items_summary.txt')

import json
import duckdb


def find_removed_items(old_records: list[dict], new_records: list[dict]) -> list[dict]:
    """
    Returns records present in old_records but absent from new_records,
    using DuckDB in-memory connection and SQL EXCEPT set operation.
    """
    con = duckdb.connect()  # in-memory, no file

    # Build VALUES clauses for old and new records
    def to_values_clause(records):
        if not records:
            return "SELECT NULL::INTEGER AS id, NULL::VARCHAR AS name, NULL::DOUBLE AS value WHERE FALSE"
        rows = []
        for r in records:
            id_val = int(r['id'])
            name_val = r['name'].replace("'", "''")
            value_val = float(r['value'])
            rows.append(f"({id_val}, '{name_val}', {value_val})")
        return "SELECT * FROM (VALUES " + ", ".join(rows) + ") AS t(id, name, value)"

    old_sql = to_values_clause(old_records)
    new_sql = to_values_clause(new_records)

    # Use EXCEPT to find rows in old not in new (EXCEPT deduplicates)
    query = f"""
        {old_sql}
        EXCEPT
        {new_sql}
    """

    result = con.execute(query).fetchall()
    con.close()

    return [{"id": int(row[0]), "name": str(row[1]), "value": float(row[2])} for row in result]


if __name__ == "__main__":
    old_records = [
        {"id": 1, "name": "alpha",   "value": 10.0},
        {"id": 2, "name": "beta",    "value": 20.0},
        {"id": 3, "name": "gamma",   "value": 30.0},
        {"id": 4, "name": "delta",   "value": 40.0},
        {"id": 5, "name": "epsilon", "value": 50.0},
        {"id": 6, "name": "zeta",    "value": 60.0},
    ]

    new_records = [
        {"id": 1, "name": "alpha",   "value": 10.0},
        {"id": 3, "name": "gamma",   "value": 30.0},
        {"id": 5, "name": "epsilon", "value": 50.0},
        {"id": 7, "name": "eta",     "value": 70.0},
    ]

    removed = find_removed_items(old_records, new_records)

    with open("removed_items.json", "w") as f:
        json.dump(removed, f, indent=2)

    print(f"Removed items: {len(removed)}")
