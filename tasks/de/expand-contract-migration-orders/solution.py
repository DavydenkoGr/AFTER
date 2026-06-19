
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
    _capture_output('validation_summary.json')

import duckdb
import json
import sys

def main():
    con = duckdb.connect()  # in-memory DuckDB

    # ── 1. Create legacy table and seed data ──────────────────────────────────
    con.execute("""
        CREATE TABLE orders (
            order_id      INTEGER PRIMARY KEY,
            customer_name TEXT
        )
    """)

    seed_rows = [
        (1, 'Alice Smith'),
        (2, 'Bob Jones'),
        (3, 'Carol White'),
        (4, 'David Brown'),
        (5, 'Eve Davis'),
        (6, 'Frank Miller'),
        (7, 'Grace Wilson'),
        (8, 'Henry Moore'),
    ]
    for order_id, customer_name in seed_rows:
        con.execute(
            "INSERT INTO orders (order_id, customer_name) VALUES (?, ?)",
            [order_id, customer_name]
        )

    # ── 2. Pre-migration validation ───────────────────────────────────────────
    pre_count = con.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    assert pre_count == 8, f"Expected 8 rows before migration, got {pre_count}"

    # ── 3. Expand: add new columns ────────────────────────────────────────────
    con.execute("ALTER TABLE orders ADD COLUMN first_name TEXT")
    con.execute("ALTER TABLE orders ADD COLUMN last_name TEXT")

    # ── 4. Backfill new columns from customer_name ────────────────────────────
    con.execute("""
        UPDATE orders
        SET
            first_name = SPLIT_PART(customer_name, ' ', 1),
            last_name  = SPLIT_PART(customer_name, ' ', 2)
        WHERE first_name IS NULL
    """)

    # ── 5. Validate after backfill ────────────────────────────────────────────
    post_count = con.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    fn_nulls   = con.execute("SELECT COUNT(*) FROM orders WHERE first_name IS NULL").fetchone()[0]
    ln_nulls   = con.execute("SELECT COUNT(*) FROM orders WHERE last_name  IS NULL").fetchone()[0]

    assert post_count == 8, f"Row count changed during migration: {post_count}"
    assert fn_nulls   == 0, f"first_name has {fn_nulls} NULLs after backfill"
    assert ln_nulls   == 0, f"last_name has {ln_nulls} NULLs after backfill"

    # ── 6. Contract: drop legacy column ──────────────────────────────────────
    con.execute("ALTER TABLE orders DROP COLUMN customer_name")

    # ── 7. Build up / down SQL strings ───────────────────────────────────────
    up_sql = (
        "ALTER TABLE orders ADD COLUMN first_name TEXT; "
        "ALTER TABLE orders ADD COLUMN last_name TEXT; "
        "UPDATE orders "
        "SET first_name = SPLIT_PART(customer_name, ' ', 1), "
        "last_name = SPLIT_PART(customer_name, ' ', 2) "
        "WHERE first_name IS NULL; "
        "ALTER TABLE orders DROP COLUMN customer_name;"
    )

    down_sql = (
        "ALTER TABLE orders ADD COLUMN customer_name TEXT; "
        "UPDATE orders "
        "SET customer_name = first_name || ' ' || last_name "
        "WHERE customer_name IS NULL; "
        "ALTER TABLE orders DROP COLUMN first_name; "
        "ALTER TABLE orders DROP COLUMN last_name;"
    )

    manifest = {
        "orders": {
            "up":   up_sql,
            "down": down_sql,
        }
    }

    with open("migration_manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)

    # ── 8. Rollback test: replay down SQL ─────────────────────────────────────
    # Execute each statement in the down SQL individually
    for stmt in down_sql.split(";"):
        stmt = stmt.strip()
        if stmt:
            con.execute(stmt)

    rollback_count = con.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    rollback_cols  = [row[0] for row in con.execute(
        "SELECT column_name FROM information_schema.columns "
        "WHERE table_name = 'orders' ORDER BY ordinal_position"
    ).fetchall()]

    # Verify rollback restored original data
    rows_after = con.execute(
        "SELECT order_id, customer_name FROM orders ORDER BY order_id"
    ).fetchall()
    expected_names = [r[1] for r in seed_rows]
    actual_names   = [r[1] for r in rows_after]
    assert actual_names == expected_names, (
        f"Rollback data mismatch: {actual_names} != {expected_names}"
    )

    # ── 9. Print validation summary ───────────────────────────────────────────
    summary = {
        "pre_migration_row_count":  pre_count,
        "post_migration_row_count": post_count,
        "first_name_null_count":    fn_nulls,
        "last_name_null_count":     ln_nulls,
        "rollback_row_count":       rollback_count,
        "rollback_columns":         rollback_cols,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
