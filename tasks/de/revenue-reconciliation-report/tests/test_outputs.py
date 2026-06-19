import os
import pytest
import pandas as pd
import numpy as np
import duckdb

OUTPUT_FILE = 'output/reconciliation_report.parquet'


@pytest.fixture(scope='module')
def report_df():
    con = duckdb.connect()
    df = con.execute(f"SELECT * FROM read_parquet('{OUTPUT_FILE}')").fetch_df()
    df['date'] = pd.to_datetime(df['date'])
    df['is_flagged'] = df['is_flagged'].astype(bool)
    con.close()
    return df


@pytest.fixture(scope='module')
def transactions_df():
    con = duckdb.connect()
    df = con.execute("SELECT * FROM read_parquet('environment/data/transactions.parquet')").fetch_df()
    df['date'] = pd.to_datetime(df['date'])
    con.close()
    return df


@pytest.fixture(scope='module')
def expected_df():
    con = duckdb.connect()
    df = con.execute("SELECT * FROM read_parquet('environment/data/expected_daily_totals.parquet')").fetch_df()
    df['date'] = pd.to_datetime(df['date'])
    con.close()
    return df


def test_output_file_exists():
    assert os.path.exists(OUTPUT_FILE), "reconciliation_report.parquet must exist"


def test_required_columns(report_df):
    required = {'region', 'date', 'daily_revenue', 'running_revenue',
                'Q1', 'Q2', 'Q3', 'Q4', 'expected_total', 'discrepancy', 'is_flagged'}
    assert required.issubset(set(report_df.columns)), (
        f"Missing columns: {required - set(report_df.columns)}"
    )


def test_no_extra_columns(report_df):
    expected_cols = {'region', 'date', 'daily_revenue', 'running_revenue',
                     'Q1', 'Q2', 'Q3', 'Q4', 'expected_total', 'discrepancy', 'is_flagged'}
    assert set(report_df.columns) == expected_cols, (
        f"Unexpected columns: {set(report_df.columns) - expected_cols}"
    )


def test_sorted_by_region_then_date(report_df):
    sorted_df = report_df.sort_values(['region', 'date']).reset_index(drop=True)
    pd.testing.assert_frame_equal(
        report_df.reset_index(drop=True)[['region', 'date']],
        sorted_df[['region', 'date']],
        check_like=False
    )


def test_all_regions_present(report_df, transactions_df):
    tx_regions = set(transactions_df['region'].unique())
    report_regions = set(report_df['region'].unique())
    assert tx_regions == report_regions


def test_row_count_matches_region_date_combinations(report_df, transactions_df):
    tx_df = transactions_df.copy()
    tx_df['date'] = pd.to_datetime(tx_df['date'])
    expected_count = tx_df.groupby(['region', 'date']).ngroups
    assert len(report_df) == expected_count


def test_daily_revenue_correct(report_df, transactions_df):
    tx_df = transactions_df.copy()
    tx_df['date'] = pd.to_datetime(tx_df['date'])
    daily = tx_df.groupby(['region', 'date'])['revenue'].sum().reset_index()
    daily.columns = ['region', 'date', 'expected_daily']
    daily['expected_daily'] = daily['expected_daily'].round(2)

    merged = report_df.merge(daily, on=['region', 'date'])
    assert len(merged) == len(report_df), "Merge lost rows"
    diff = (merged['daily_revenue'] - merged['expected_daily']).abs()
    assert diff.max() < 0.01, f"Max daily_revenue discrepancy: {diff.max()}"


def test_running_revenue_is_cumulative(report_df):
    for region, grp in report_df.groupby('region'):
        grp = grp.sort_values('date').reset_index(drop=True)
        cumsum = grp['daily_revenue'].cumsum().round(2)
        diff = (grp['running_revenue'] - cumsum).abs()
        assert diff.max() < 0.02, (
            f"Region {region}: running_revenue mismatch, max diff={diff.max()}"
        )


def test_running_revenue_resets_per_region(report_df):
    # Each region's running revenue should start near its first day's revenue
    for region, grp in report_df.groupby('region'):
        grp = grp.sort_values('date').reset_index(drop=True)
        first_running = grp.iloc[0]['running_revenue']
        first_daily = grp.iloc[0]['daily_revenue']
        assert abs(first_running - first_daily) < 0.02, (
            f"Region {region}: first running_revenue {first_running} != first daily {first_daily}"
        )


def test_quarterly_columns_sum_to_annual(report_df, transactions_df):
    # For each region, Q1+Q2+Q3+Q4 should equal total annual revenue
    tx_df = transactions_df.copy()
    tx_df['date'] = pd.to_datetime(tx_df['date'])
    annual = tx_df.groupby('region')['revenue'].sum().round(2)

    for region, grp in report_df.groupby('region'):
        q_sum = round(grp.iloc[0]['Q1'] + grp.iloc[0]['Q2'] +
                      grp.iloc[0]['Q3'] + grp.iloc[0]['Q4'], 2)
        expected_annual = annual[region]
        assert abs(q_sum - expected_annual) < 0.05, (
            f"Region {region}: Q1+Q2+Q3+Q4={q_sum} != annual={expected_annual}"
        )


def test_quarterly_values_same_within_region(report_df):
    # Q1/Q2/Q3/Q4 should be constant for all rows of the same region
    for region, grp in report_df.groupby('region'):
        for col in ['Q1', 'Q2', 'Q3', 'Q4']:
            vals = grp[col].unique()
            assert len(vals) == 1, (
                f"Region {region}, column {col} has multiple values: {vals}"
            )


def test_missing_expected_totals_flagged(report_df, expected_df):
    exp_df = expected_df.copy()
    exp_df['date'] = pd.to_datetime(exp_df['date'])
    exp_keys = set(zip(exp_df['region'], exp_df['date']))

    for _, row in report_df.iterrows():
        key = (row['region'], row['date'])
        if key not in exp_keys:
            assert pd.isna(row['expected_total']), (
                f"Row {key} should have null expected_total"
            )
            assert row['is_flagged'] == True, (
                f"Row {key} with null expected_total should be flagged"
            )


def test_large_discrepancy_flagged(report_df):
    # Rows where abs(discrepancy) > 50 must be flagged
    mask = report_df['discrepancy'].notna() & (report_df['discrepancy'].abs() > 50.0)
    flagged = report_df.loc[mask, 'is_flagged']
    assert flagged.all(), (
        f"Some rows with |discrepancy|>50 are not flagged: {(~flagged).sum()} rows"
    )


def test_small_discrepancy_not_flagged(report_df):
    # Rows where abs(discrepancy) <= 50 and expected_total is not null should NOT be flagged
    mask = (report_df['discrepancy'].notna() &
            (report_df['discrepancy'].abs() <= 50.0))
    not_flagged = report_df.loc[mask, 'is_flagged']
    assert (~not_flagged).all(), (
        f"Some rows with |discrepancy|<=50 are incorrectly flagged: {not_flagged.sum()} rows"
    )


def test_discrepancy_is_null_when_expected_is_null(report_df):
    null_expected = report_df['expected_total'].isna()
    assert report_df.loc[null_expected, 'discrepancy'].isna().all(), (
        "discrepancy must be null when expected_total is null"
    )


def test_discrepancy_calculation_correct(report_df):
    non_null = report_df[report_df['expected_total'].notna()].copy()
    computed = (non_null['daily_revenue'] - non_null['expected_total']).round(2)
    diff = (non_null['discrepancy'] - computed).abs()
    assert diff.max() < 0.02, f"discrepancy calculation wrong, max diff={diff.max()}"


def test_is_flagged_is_boolean(report_df):
    assert report_df['is_flagged'].dtype == bool or report_df['is_flagged'].dtype == object, (
        "is_flagged should be boolean"
    )
    # All values should be True or False
    unique_vals = set(report_df['is_flagged'].unique())
    assert unique_vals.issubset({True, False})


def test_some_rows_are_flagged(report_df):
    # Given the data generation, there should be some flagged rows
    assert report_df['is_flagged'].sum() > 0, "Expected at least some flagged rows"


def test_some_rows_not_flagged(report_df):
    # Most rows should not be flagged
    assert (~report_df['is_flagged']).sum() > 0, "Expected at least some non-flagged rows"


def test_four_regions_in_output(report_df):
    assert len(report_df['region'].unique()) == 4


def test_date_column_is_datetime(report_df):
    assert pd.api.types.is_datetime64_any_dtype(report_df['date']), (
        "date column should be datetime type"
    )


def test_revenue_values_rounded_to_2_decimal(report_df):
    for col in ['daily_revenue', 'running_revenue', 'Q1', 'Q2', 'Q3', 'Q4']:
        vals = report_df[col].dropna()
        rounded = vals.round(2)
        diff = (vals - rounded).abs()
        assert diff.max() < 1e-9, f"Column {col} has values not rounded to 2 decimals"


def test_no_duplicate_region_date_pairs(report_df):
    dupes = report_df.duplicated(subset=['region', 'date'])
    assert not dupes.any(), f"Found {dupes.sum()} duplicate (region, date) pairs"
