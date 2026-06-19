import csv
import math
from pathlib import Path
from datetime import date, timedelta


def load_features():
    rows = []
    with open('output/features.csv', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows

def load_sales():
    rows = []
    with open('environment/data/store_sales.csv', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def test_features_csv_exists():
    assert Path('output/features.csv').exists(), 'features.csv was not created'


def test_output_row_count():
    sales = load_sales()
    features = load_features()
    assert len(features) == len(sales), (
        f'Expected {len(sales)} rows, got {len(features)}'
    )


def test_output_columns():
    features = load_features()
    assert len(features) > 0
    expected_cols = ['store_id', 'sale_date', 'daily_revenue', 'ma7_revenue', 'ytd_revenue', 'wow_delta']
    assert list(features[0].keys()) == expected_cols, (
        f'Columns mismatch: {list(features[0].keys())}'
    )


def test_sorted_by_store_then_date():
    features = load_features()
    keys = [(r['store_id'], r['sale_date']) for r in features]
    assert keys == sorted(keys), 'Output is not sorted by store_id then sale_date'


def test_all_stores_present():
    features = load_features()
    store_ids = set(r['store_id'] for r in features)
    assert store_ids == {'S001', 'S002', 'S003', 'S004'}


def test_each_store_has_60_rows():
    features = load_features()
    from collections import Counter
    counts = Counter(r['store_id'] for r in features)
    for store, count in counts.items():
        assert count == 60, f'Store {store} has {count} rows, expected 60'


def test_wow_delta_null_for_first_7_rows_per_store():
    features = load_features()
    from collections import defaultdict
    store_rows = defaultdict(list)
    for r in features:
        store_rows[r['store_id']].append(r)
    for store, rows in store_rows.items():
        for i, row in enumerate(rows):
            if i < 7:
                assert row['wow_delta'] == '', (
                    f'Store {store} row {i} wow_delta should be empty, got {row["wow_delta"]}'
                )
            else:
                assert row['wow_delta'] != '', (
                    f'Store {store} row {i} wow_delta should not be empty'
                )


def test_wow_delta_values_correct():
    features = load_features()
    from collections import defaultdict
    store_rows = defaultdict(list)
    for r in features:
        store_rows[r['store_id']].append(r)
    for store, rows in store_rows.items():
        for i in range(7, len(rows)):
            current_rev = float(rows[i]['daily_revenue'])
            prev_rev = float(rows[i - 7]['daily_revenue'])
            expected_delta = round(current_rev - prev_rev, 4)
            actual_delta = round(float(rows[i]['wow_delta']), 4)
            assert abs(actual_delta - expected_delta) < 0.001, (
                f'Store {store} row {i}: expected wow_delta={expected_delta}, got {actual_delta}'
            )


def test_ma7_first_row_equals_daily_revenue():
    """For the first row of each store, ma7 should equal daily_revenue (only 1 data point)."""
    features = load_features()
    from collections import defaultdict
    store_rows = defaultdict(list)
    for r in features:
        store_rows[r['store_id']].append(r)
    for store, rows in store_rows.items():
        rev = float(rows[0]['daily_revenue'])
        ma7 = float(rows[0]['ma7_revenue'])
        assert abs(ma7 - rev) < 0.01, (
            f'Store {store} first row: ma7={ma7} should equal daily_revenue={rev}'
        )


def test_ma7_values_correct_at_row_7():
    """At row index 6 (7th row), ma7 should be average of first 7 rows."""
    features = load_features()
    from collections import defaultdict
    store_rows = defaultdict(list)
    for r in features:
        store_rows[r['store_id']].append(r)
    for store, rows in store_rows.items():
        first7 = [float(rows[i]['daily_revenue']) for i in range(7)]
        expected_ma7 = round(sum(first7) / 7, 4)
        actual_ma7 = round(float(rows[6]['ma7_revenue']), 4)
        assert abs(actual_ma7 - expected_ma7) < 0.01, (
            f'Store {store} row 6: expected ma7={expected_ma7}, got {actual_ma7}'
        )


def test_ytd_revenue_cumulative():
    """YTD revenue should be strictly increasing (all revenues > 0)."""
    features = load_features()
    from collections import defaultdict
    store_rows = defaultdict(list)
    for r in features:
        store_rows[r['store_id']].append(r)
    for store, rows in store_rows.items():
        ytd_vals = [float(r['ytd_revenue']) for r in rows]
        for i in range(1, len(ytd_vals)):
            assert ytd_vals[i] > ytd_vals[i - 1], (
                f'Store {store}: ytd_revenue not increasing at row {i}'
            )


def test_ytd_first_row_equals_daily_revenue():
    features = load_features()
    from collections import defaultdict
    store_rows = defaultdict(list)
    for r in features:
        store_rows[r['store_id']].append(r)
    for store, rows in store_rows.items():
        rev = float(rows[0]['daily_revenue'])
        ytd = float(rows[0]['ytd_revenue'])
        assert abs(ytd - rev) < 0.01, (
            f'Store {store} first row: ytd={ytd} should equal daily_revenue={rev}'
        )


def test_ytd_last_row_equals_total_revenue():
    features = load_features()
    from collections import defaultdict
    store_rows = defaultdict(list)
    for r in features:
        store_rows[r['store_id']].append(r)
    for store, rows in store_rows.items():
        total = sum(float(r['daily_revenue']) for r in rows)
        ytd_last = float(rows[-1]['ytd_revenue'])
        assert abs(ytd_last - total) < 0.1, (
            f'Store {store}: last ytd={ytd_last} should equal total={total}'
        )


def test_numeric_precision_4_decimal_places():
    """All numeric fields should have at most 4 decimal places."""
    features = load_features()
    for i, row in enumerate(features[:20]):
        for col in ['ma7_revenue', 'ytd_revenue']:
            val_str = row[col]
            if '.' in val_str:
                decimals = len(val_str.split('.')[1])
                assert decimals <= 4, (
                    f'Row {i} col {col}: {val_str} has more than 4 decimal places'
                )
        if row['wow_delta'] and '.' in row['wow_delta']:
            decimals = len(row['wow_delta'].split('.')[1])
            assert decimals <= 4, (
                f'Row {i} wow_delta: {row["wow_delta"]} has more than 4 decimal places'
            )


def test_daily_revenue_matches_input():
    """daily_revenue in output should match input values."""
    sales = load_sales()
    features = load_features()
    # Build lookup from (store_id, sale_date) -> daily_revenue
    sales_lookup = {(r['store_id'], r['sale_date']): float(r['daily_revenue']) for r in sales}
    for row in features:
        key = (row['store_id'], row['sale_date'])
        assert key in sales_lookup, f'Key {key} not found in sales'
        expected = sales_lookup[key]
        actual = float(row['daily_revenue'])
        assert abs(actual - expected) < 0.001, (
            f'daily_revenue mismatch for {key}: expected {expected}, got {actual}'
        )


def test_no_extra_columns():
    features = load_features()
    assert len(features) > 0
    assert len(features[0].keys()) == 6, (
        f'Expected 6 columns, got {len(features[0].keys())}: {list(features[0].keys())}'
    )


def test_ma7_window_correct_at_row_10():
    """At row index 9 (10th row), ma7 should be average of rows 3-9 (7 rows)."""
    features = load_features()
    from collections import defaultdict
    store_rows = defaultdict(list)
    for r in features:
        store_rows[r['store_id']].append(r)
    for store, rows in store_rows.items():
        window = [float(rows[i]['daily_revenue']) for i in range(3, 10)]
        expected_ma7 = round(sum(window) / 7, 4)
        actual_ma7 = round(float(rows[9]['ma7_revenue']), 4)
        assert abs(actual_ma7 - expected_ma7) < 0.01, (
            f'Store {store} row 9: expected ma7={expected_ma7}, got {actual_ma7}'
        )
