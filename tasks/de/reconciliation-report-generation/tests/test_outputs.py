import pathlib
import numpy as np
import pyarrow.parquet as pq
import pytest

REPORT = 'output/reconciliation_report.parquet'


@pytest.fixture(scope='module')
def report():
    table = pq.read_table(REPORT)
    return table.to_pandas()


# ── File existence ─────────────────────────────────────────────────────────────
def test_parquet_file_exists():
    assert pathlib.Path(REPORT).exists(), "reconciliation_report.parquet not found"


# ── Schema ────────────────────────────────────────────────────────────────────
def test_parquet_readable_by_pyarrow():
    table = pq.read_table(REPORT)
    assert table is not None


def test_required_columns_present(report):
    required = {'column_name', 'test_used', 'test_statistic',
                'p_value', 'effect_size', 'effect_size_name', 'significant'}
    assert required.issubset(set(report.columns))


def test_exactly_five_rows(report):
    assert len(report) == 5


def test_column_name_dtype(report):
    assert report['column_name'].dtype == object  # string


def test_test_statistic_dtype(report):
    assert report['test_statistic'].dtype == np.float64


def test_p_value_dtype(report):
    assert report['p_value'].dtype == np.float64


def test_effect_size_dtype(report):
    assert report['effect_size'].dtype == np.float64


def test_significant_dtype(report):
    assert report['significant'].dtype == bool


# ── Row completeness ──────────────────────────────────────────────────────────
def test_all_five_columns_present_in_report(report):
    expected_cols = {
        'account_balance', 'credit_score', 'annual_income',
        'days_since_last_txn', 'loyalty_points'
    }
    assert set(report['column_name'].tolist()) == expected_cols


# ── Test selection logic ──────────────────────────────────────────────────────
def test_test_used_values_are_valid(report):
    valid = {'ttest_pooled', 'ttest_welch', 'mannwhitneyu'}
    for val in report['test_used']:
        assert val in valid, f"Unexpected test_used value: {val}"


def test_effect_size_name_values_are_valid(report):
    valid = {'cohens_d', 'cliffs_delta'}
    for val in report['effect_size_name']:
        assert val in valid, f"Unexpected effect_size_name: {val}"


def test_parametric_tests_use_cohens_d(report):
    """Rows using t-tests must report Cohen's d."""
    parametric = report[report['test_used'].isin(['ttest_pooled', 'ttest_welch'])]
    for _, row in parametric.iterrows():
        assert row['effect_size_name'] == 'cohens_d', (
            f"Column {row['column_name']} uses {row['test_used']} but reports {row['effect_size_name']}"
        )


def test_nonparametric_tests_use_cliffs_delta(report):
    """Rows using Mann-Whitney must report Cliff's delta."""
    nonparam = report[report['test_used'] == 'mannwhitneyu']
    for _, row in nonparam.iterrows():
        assert row['effect_size_name'] == 'cliffs_delta', (
            f"Column {row['column_name']} uses mannwhitneyu but reports {row['effect_size_name']}"
        )


# ── P-value sanity ────────────────────────────────────────────────────────────
def test_p_values_in_valid_range(report):
    assert (report['p_value'] >= 0).all()
    assert (report['p_value'] <= 1).all()


def test_significant_flag_consistent_with_p_value(report):
    for _, row in report.iterrows():
        expected_sig = row['p_value'] < 0.05
        assert row['significant'] == expected_sig, (
            f"Column {row['column_name']}: significant={row['significant']} "
            f"but p_value={row['p_value']:.4f}"
        )


# ── Domain-specific expectations ──────────────────────────────────────────────
def test_loyalty_points_is_significant(report):
    """Large mean shift (+150) must be detected as significant."""
    row = report[report['column_name'] == 'loyalty_points'].iloc[0]
    assert row['significant'], (
        f"loyalty_points should be significant (p={row['p_value']:.6f})"
    )


def test_loyalty_points_large_effect(report):
    """loyalty_points has a large effect size (Cohen's d > 0.8 or |Cliff's delta| > 0.47)."""
    row = report[report['column_name'] == 'loyalty_points'].iloc[0]
    es = abs(row['effect_size'])
    if row['effect_size_name'] == 'cohens_d':
        assert es > 0.8, f"Expected large Cohen's d for loyalty_points, got {es:.3f}"
    else:
        assert es > 0.47, f"Expected large Cliff's delta for loyalty_points, got {es:.3f}"


def test_account_balance_not_significant(report):
    """account_balance has identical distributions — should NOT be significant."""
    row = report[report['column_name'] == 'account_balance'].iloc[0]
    assert not row['significant'], (
        f"account_balance should not be significant (p={row['p_value']:.4f})"
    )


def test_annual_income_uses_nonparametric(report):
    """annual_income is log-normal (heavy skew) — should use Mann-Whitney."""
    row = report[report['column_name'] == 'annual_income'].iloc[0]
    assert row['test_used'] == 'mannwhitneyu', (
        f"annual_income should use mannwhitneyu, got {row['test_used']}"
    )


def test_days_since_last_txn_variance_difference(report):
    """days_since_last_txn has very different variances — if parametric, should use Welch."""
    row = report[report['column_name'] == 'days_since_last_txn'].iloc[0]
    # Either Welch (parametric, unequal var) or Mann-Whitney (non-parametric) is acceptable
    assert row['test_used'] in ('ttest_welch', 'mannwhitneyu'), (
        f"days_since_last_txn with unequal variances should use Welch or MWU, got {row['test_used']}"
    )


def test_no_null_values(report):
    assert not report.isnull().any().any(), "Report contains null values"


def test_cliffs_delta_in_minus_one_to_one(report):
    """Cliff's delta must be in [-1, 1]."""
    cd_rows = report[report['effect_size_name'] == 'cliffs_delta']
    for _, row in cd_rows.iterrows():
        assert -1.0 <= row['effect_size'] <= 1.0, (
            f"Cliff's delta out of range for {row['column_name']}: {row['effect_size']}"
        )
