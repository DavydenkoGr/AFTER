#!/usr/bin/env python3
"""Perform additive migration with backfill and rollback validation.

Runs from cwd = task_root/output/
Copies ../environment/data/events.db to events.db and migrates that output copy
Writes outputs as bare names (down_migration.sql, migration_report.json)
"""
import duckdb
import json
import shutil
from pathlib import Path

BATCH_SIZE = 100

CATEGORY_MAP = {
    'click': 'interaction',
    'view': 'interaction',
    'purchase': 'transaction',
    'signup': 'lifecycle',
    'logout': 'lifecycle',
}

def run_migration():
    input_db = Path("../environment/data/events.db")
    output_db = Path("events.db")
    if output_db.exists():
        output_db.unlink()
    shutil.copy2(input_db, output_db)
    con = duckdb.connect(str(output_db))

    # --- Pre-migration row count ---
    rows_before = con.execute('SELECT COUNT(*) FROM events').fetchone()[0]

    # --- UP MIGRATION: additive changes before destructive ---
    # Add event_category column (VARCHAR(32))
    con.execute('ALTER TABLE events ADD COLUMN event_category VARCHAR(32)')
    # Add processed_at column (TIMESTAMP)
    con.execute('ALTER TABLE events ADD COLUMN processed_at TIMESTAMP')

    # --- BACKFILL in batches of BATCH_SIZE ---
    max_id = con.execute('SELECT MAX(event_id) FROM events').fetchone()[0]
    min_id = con.execute('SELECT MIN(event_id) FROM events').fetchone()[0]

    batch_start = min_id
    while batch_start <= max_id:
        batch_end = batch_start + BATCH_SIZE - 1
        # Backfill event_category using CASE mapping
        con.execute(f'''
            UPDATE events
            SET event_category = CASE event_type
                WHEN 'click'    THEN 'interaction'
                WHEN 'view'     THEN 'interaction'
                WHEN 'purchase' THEN 'transaction'
                WHEN 'signup'   THEN 'lifecycle'
                WHEN 'logout'   THEN 'lifecycle'
                ELSE NULL
            END,
            processed_at = created_at
            WHERE event_id BETWEEN {batch_start} AND {batch_end}
        ''')
        batch_start += BATCH_SIZE

    # --- VALIDATION ---
    rows_after = con.execute('SELECT COUNT(*) FROM events').fetchone()[0]
    if rows_after != rows_before:
        raise ValueError(f'Row count changed: {rows_before} -> {rows_after}')

    null_event_category = con.execute(
        'SELECT COUNT(*) FROM events WHERE event_category IS NULL'
    ).fetchone()[0]
    if null_event_category != 0:
        raise ValueError(f'event_category has {null_event_category} NULLs after backfill')

    null_processed_at = con.execute(
        'SELECT COUNT(*) FROM events WHERE processed_at IS NULL'
    ).fetchone()[0]
    if null_processed_at != 0:
        raise ValueError(f'processed_at has {null_processed_at} NULLs after backfill')

    # Validate sample records for each event_type
    category_samples = {}
    for event_type, expected_category in CATEGORY_MAP.items():
        row = con.execute(
            'SELECT event_category FROM events WHERE event_type = ? LIMIT 1',
            [event_type]
        ).fetchone()
        if row is None:
            # event_type may not exist in seeded data — skip if absent
            continue
        actual_category = row[0]
        if actual_category != expected_category:
            raise ValueError(
                f'event_type={event_type}: expected category={expected_category}, got={actual_category}'
            )
        category_samples[event_type] = actual_category

    # --- DOWN MIGRATION SCRIPT ---
    down_sql = (
        'ALTER TABLE events DROP COLUMN event_category;\n'
        'ALTER TABLE events DROP COLUMN processed_at;\n'
    )
    with open('down_migration.sql', 'w') as f:
        f.write(down_sql)

    # --- APPLY ROLLBACK and verify ---
    con.execute('ALTER TABLE events DROP COLUMN event_category')
    con.execute('ALTER TABLE events DROP COLUMN processed_at')

    columns_after_rollback = [
        row[0] for row in con.execute(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name = 'events' ORDER BY ordinal_position"
        ).fetchall()
    ]

    expected_original_cols = {'event_id', 'user_id', 'event_type', 'created_at'}
    if set(columns_after_rollback) != expected_original_cols:
        raise ValueError(
            f'After rollback, columns are {columns_after_rollback}, expected {sorted(expected_original_cols)}'
        )

    rollback_applied = True

    con.close()

    # --- WRITE REPORT ---
    report = {
        'rows_before': rows_before,
        'rows_after': rows_after,
        'null_event_category': null_event_category,
        'null_processed_at': null_processed_at,
        'category_samples': category_samples,
        'rollback_applied': rollback_applied,
        'columns_after_rollback': columns_after_rollback,
    }
    with open('migration_report.json', 'w') as f:
        json.dump(report, f, indent=2)

    print('Migration complete. Report written to migration_report.json')
    print(f'rows_before={rows_before}, rows_after={rows_after}')
    print(f'null_event_category={null_event_category}, null_processed_at={null_processed_at}')
    print(f'rollback_applied={rollback_applied}')
    print(f'columns_after_rollback={columns_after_rollback}')


if __name__ == '__main__':
    run_migration()
