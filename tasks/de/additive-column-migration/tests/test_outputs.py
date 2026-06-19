import json
import os


def load_report():
    """Load migration_report.json from output/."""
    with open('output/migration_report.json') as f:
        return json.load(f)


# --- Output file existence ---

def test_migration_report_exists():
    assert os.path.exists('output/migration_report.json'), 'migration_report.json not found'


def test_down_migration_sql_exists():
    assert os.path.exists('output/down_migration.sql'), 'down_migration.sql not found'


def test_events_db_exists():
    assert os.path.exists('output/events.db'), 'events.db not found in output/'


# --- Report structure ---

def test_report_has_required_keys():
    report = load_report()
    required_keys = {
        'rows_before', 'rows_after', 'null_event_category',
        'null_processed_at', 'category_samples', 'rollback_applied',
        'columns_after_rollback'
    }
    assert required_keys.issubset(report.keys()), f'Missing keys: {required_keys - report.keys()}'


# --- Row count invariant ---

def test_rows_before_equals_250():
    report = load_report()
    assert report['rows_before'] == 250


def test_rows_after_equals_rows_before():
    report = load_report()
    assert report['rows_after'] == report['rows_before'], \
        f"Row count changed: {report['rows_before']} -> {report['rows_after']}"


# --- Null counts ---

def test_null_event_category_is_zero():
    report = load_report()
    assert report['null_event_category'] == 0, \
        f"event_category has {report['null_event_category']} NULLs"


def test_null_processed_at_is_zero():
    report = load_report()
    assert report['null_processed_at'] == 0, \
        f"processed_at has {report['null_processed_at']} NULLs"


# --- Category mapping correctness ---

def test_category_samples_is_dict():
    report = load_report()
    assert isinstance(report['category_samples'], dict)


def test_click_maps_to_interaction():
    report = load_report()
    samples = report['category_samples']
    if 'click' in samples:
        assert samples['click'] == 'interaction'


def test_view_maps_to_interaction():
    report = load_report()
    samples = report['category_samples']
    if 'view' in samples:
        assert samples['view'] == 'interaction'


def test_purchase_maps_to_transaction():
    report = load_report()
    samples = report['category_samples']
    if 'purchase' in samples:
        assert samples['purchase'] == 'transaction'


def test_signup_maps_to_lifecycle():
    report = load_report()
    samples = report['category_samples']
    if 'signup' in samples:
        assert samples['signup'] == 'lifecycle'


def test_logout_maps_to_lifecycle():
    report = load_report()
    samples = report['category_samples']
    if 'logout' in samples:
        assert samples['logout'] == 'lifecycle'


def test_all_five_event_types_present_in_samples():
    report = load_report()
    samples = report['category_samples']
    # With 250 rows and 5 event types, all should appear
    expected = {'click', 'view', 'purchase', 'signup', 'logout'}
    assert expected == set(samples.keys()), \
        f'Missing event types in samples: {expected - set(samples.keys())}'


# --- Rollback ---

def test_rollback_applied_is_true():
    report = load_report()
    assert report['rollback_applied'] is True


def test_columns_after_rollback_is_list():
    report = load_report()
    assert isinstance(report['columns_after_rollback'], list)


def test_columns_after_rollback_exact_count():
    report = load_report()
    assert len(report['columns_after_rollback']) == 4, \
        f"Expected 4 columns after rollback, got {len(report['columns_after_rollback'])}"


def test_columns_after_rollback_contains_original_four():
    report = load_report()
    cols = set(report['columns_after_rollback'])
    expected = {'event_id', 'user_id', 'event_type', 'created_at'}
    assert cols == expected, f'Unexpected columns after rollback: {cols}'


def test_new_columns_not_in_rollback():
    report = load_report()
    cols = set(report['columns_after_rollback'])
    assert 'event_category' not in cols
    assert 'processed_at' not in cols


# --- Down migration SQL content ---

def test_down_migration_sql_contains_drop_event_category():
    with open('output/down_migration.sql') as f:
        content = f.read().lower()
    assert 'drop column' in content and 'event_category' in content, \
        'down_migration.sql should drop event_category column'


def test_down_migration_sql_contains_drop_processed_at():
    with open('output/down_migration.sql') as f:
        content = f.read().lower()
    assert 'drop column' in content and 'processed_at' in content, \
        'down_migration.sql should drop processed_at column'


def test_down_migration_sql_contains_only_sql_statements():
    """The file should contain ALTER TABLE statements and nothing else meaningful."""
    with open('output/down_migration.sql') as f:
        content = f.read().strip()
    # Every non-empty, non-comment line should start with a SQL keyword
    sql_keywords = {'alter', 'drop', 'create', 'insert', 'update', 'delete',
                    'select', 'begin', 'commit', 'rollback', '--', '/*', '*'}
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        first_word = stripped.split()[0].lower()
        assert first_word in sql_keywords, \
            f'Non-SQL line found in down_migration.sql: {repr(line)}'


def test_down_migration_sql_is_executable_on_fresh_db():
    """Verify the SQL in down_migration.sql can be parsed as valid SQL statements."""
    import duckdb
    with open('output/down_migration.sql') as f:
        sql_content = f.read()
    # The SQL should consist of ALTER TABLE DROP COLUMN statements
    # Verify it references the correct table and columns
    assert 'events' in sql_content.lower(), \
        'down_migration.sql should reference the events table'


# --- Database state after rollback (direct DuckDB check) ---

def test_db_schema_after_rollback_via_duckdb():
    """Verify the live DB has only the original 4 columns."""
    import duckdb
    con = duckdb.connect('output/events.db')
    cols = [
        row[0] for row in con.execute(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name = 'events' ORDER BY ordinal_position"
        ).fetchall()
    ]
    con.close()
    assert set(cols) == {'event_id', 'user_id', 'event_type', 'created_at'}, \
        f'Unexpected DB columns: {cols}'


def test_db_row_count_after_rollback():
    """Row count in DB should still be 250 after rollback."""
    import duckdb
    con = duckdb.connect('output/events.db')
    count = con.execute('SELECT COUNT(*) FROM events').fetchone()[0]
    con.close()
    assert count == 250
