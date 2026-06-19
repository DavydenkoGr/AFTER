import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest


# ── Output file existence ─────────────────────────────────────────────────────

def test_parquet_file_exists():
    assert Path('output/lag_summary.parquet').exists(), 'lag_summary.parquet not found'


def test_kw_json_file_exists():
    assert Path('output/kw_result.json').exists(), 'kw_result.json not found'


# ── Parquet schema ────────────────────────────────────────────────────────────

@pytest.fixture(scope='module')
def summary():
    return pd.read_csv('output/lag_summary.parquet')


@pytest.fixture(scope='module')
def kw():
    with open('output/kw_result.json') as f:
        return json.load(f)


def test_parquet_required_columns(summary):
    required = {
        'consumer_group', 'partition', 'mean_lag', 'median_lag',
        'iqr_lag', 'ci_lower', 'ci_upper', 'outlier_flag', 'normality_passed'
    }
    assert required.issubset(set(summary.columns)), (
        f'Missing columns: {required - set(summary.columns)}'
    )


def test_parquet_row_count(summary):
    # 3 groups × 4 partitions = 12 rows
    assert len(summary) == 12, f'Expected 12 rows, got {len(summary)}'


def test_parquet_no_nan(summary):
    numeric_cols = ['mean_lag', 'median_lag', 'iqr_lag', 'ci_lower', 'ci_upper']
    for col in numeric_cols:
        assert summary[col].notna().all(), f'NaN found in column {col}'


def test_parquet_no_inf(summary):
    numeric_cols = ['mean_lag', 'median_lag', 'iqr_lag', 'ci_lower', 'ci_upper']
    for col in numeric_cols:
        assert np.isfinite(summary[col].values).all(), f'Inf found in column {col}'


def test_consumer_groups_present(summary):
    groups = set(summary['consumer_group'].unique())
    assert 'group-alpha' in groups
    assert 'group-beta' in groups
    assert 'group-gamma' in groups


def test_partitions_present(summary):
    for group in ['group-alpha', 'group-beta', 'group-gamma']:
        parts = set(summary[summary['consumer_group'] == group]['partition'].unique())
        assert parts == {0, 1, 2, 3}, f'Group {group} missing partitions: {parts}'


def test_ci_ordering(summary):
    """CI lower must be <= CI upper for every row."""
    assert (summary['ci_lower'] <= summary['ci_upper']).all(), \
        'ci_lower > ci_upper in some rows'


def test_mean_positive(summary):
    assert (summary['mean_lag'] >= 0).all(), 'Negative mean_lag found'


def test_iqr_non_negative(summary):
    assert (summary['iqr_lag'] >= 0).all(), 'Negative IQR found'


def test_outlier_flag_dtype(summary):
    assert summary['outlier_flag'].dtype == bool or \
           summary['outlier_flag'].dtype == object or \
           str(summary['outlier_flag'].dtype) in ('bool', 'boolean'), \
        f'outlier_flag dtype unexpected: {summary["outlier_flag"].dtype}'


def test_outlier_flag_consistent_with_ci_lower(summary):
    """outlier_flag must be True iff ci_lower > 500."""
    expected = summary['ci_lower'] > 500.0
    actual = summary['outlier_flag'].astype(bool)
    assert (expected == actual).all(), \
        'outlier_flag does not match ci_lower > 500 criterion'


def test_gamma_group_has_high_mean(summary):
    """group-gamma was injected with elevated lag; its mean should be highest."""
    means = summary.groupby('consumer_group')['mean_lag'].mean()
    assert means['group-gamma'] > means['group-alpha'], \
        'group-gamma mean not higher than group-alpha'
    assert means['group-gamma'] > means['group-beta'], \
        'group-gamma mean not higher than group-beta'


def test_gamma_partitions_flagged_as_outliers(summary):
    """At least some group-gamma partitions should be flagged as outliers."""
    gamma_flags = summary[summary['consumer_group'] == 'group-gamma']['outlier_flag'].astype(bool)
    assert gamma_flags.any(), 'No group-gamma partitions flagged as outliers'


def test_alpha_partitions_not_all_outliers(summary):
    """group-alpha has low lag; not all partitions should be outliers."""
    alpha_flags = summary[summary['consumer_group'] == 'group-alpha']['outlier_flag'].astype(bool)
    assert not alpha_flags.all(), 'All group-alpha partitions incorrectly flagged'


# ── kw_result.json checks ─────────────────────────────────────────────────────

def test_kw_json_keys(kw):
    assert 'statistic' in kw
    assert 'p_value' in kw
    assert 'eta_squared' in kw


def test_kw_statistic_positive(kw):
    assert kw['statistic'] > 0, 'Kruskal-Wallis H statistic should be positive'


def test_kw_p_value_significant(kw):
    """With injected elevated lag in group-gamma, KW test must be significant."""
    assert kw['p_value'] < 0.05, (
        f'Expected significant KW p-value, got {kw["p_value"]}'
    )


def test_kw_p_value_range(kw):
    assert 0.0 <= kw['p_value'] <= 1.0, f'p_value out of [0,1]: {kw["p_value"]}'


def test_eta_squared_range(kw):
    """Eta-squared must be in [0, 1]."""
    assert 0.0 <= kw['eta_squared'] <= 1.0, (
        f'eta_squared out of [0,1]: {kw["eta_squared"]}'
    )


def test_eta_squared_large_effect(kw):
    """With a strongly injected group, eta-squared should indicate large effect (>0.14)."""
    assert kw['eta_squared'] > 0.14, (
        f'Expected large effect size (>0.14), got eta_squared={kw["eta_squared"]}'
    )


def test_normality_passed_dtype(summary):
    """normality_passed must be boolean-like."""
    vals = summary['normality_passed'].unique()
    for v in vals:
        assert v in (True, False, 0, 1), f'Unexpected normality_passed value: {v}'


def test_normality_gamma_fails(summary):
    """group-gamma has heavily skewed lag; normality should fail."""
    gamma_norm = summary[summary['consumer_group'] == 'group-gamma']['normality_passed'].astype(bool)
    # All rows for the same group should have the same normality_passed value
    assert gamma_norm.nunique() == 1, 'normality_passed inconsistent within group-gamma'
    assert not gamma_norm.iloc[0], 'group-gamma should fail normality (skewed data)'


def test_normality_consistent_within_group(summary):
    """All partitions of the same group must share the same normality_passed value."""
    for group, gdf in summary.groupby('consumer_group'):
        assert gdf['normality_passed'].nunique() == 1, (
            f'normality_passed varies within group {group}'
        )
