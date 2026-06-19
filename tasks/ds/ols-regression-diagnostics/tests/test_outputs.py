import json
import math
import os

import pytest


@pytest.fixture(scope='module')
def ols_results():
    """Return parsed JSON from output/ols_results.json."""
    with open('output/ols_results.json') as f:
        data = json.load(f)
    return data


# ── 1. File existence ──────────────────────────────────────────────────────

def test_output_file_exists():
    assert os.path.isfile('output/ols_results.json')


# ── 2. Valid JSON ──────────────────────────────────────────────────────────

def test_output_is_valid_json(ols_results):
    assert isinstance(ols_results, dict)


# ── 3. Top-level keys ─────────────────────────────────────────────────────

REQUIRED_KEYS = {
    'r_squared', 'adj_r_squared', 'n_obs', 'n_predictors',
    'coefficients', 'p_values',
    'shapiro_stat', 'shapiro_p', 'shapiro_normal',
    'bp_stat', 'bp_p', 'bp_homoscedastic',
    'durbin_watson', 'dw_independent',
}

def test_all_required_keys_present(ols_results):
    missing = REQUIRED_KEYS - set(ols_results.keys())
    assert missing == set(), f"Missing keys: {missing}"


def test_no_extra_top_level_keys(ols_results):
    extra = set(ols_results.keys()) - REQUIRED_KEYS
    assert extra == set(), f"Unexpected extra keys: {extra}"


# ── 4. n_obs and n_predictors ─────────────────────────────────────────────

def test_n_obs_is_200(ols_results):
    assert ols_results['n_obs'] == 200


def test_n_predictors_is_3(ols_results):
    assert ols_results['n_predictors'] == 3


# ── 5. R-squared range ────────────────────────────────────────────────────

def test_r_squared_in_expected_range(ols_results):
    assert 0.70 <= ols_results['r_squared'] <= 0.99, (
        f"r_squared={ols_results['r_squared']} out of [0.70, 0.99]"
    )


def test_adj_r_squared_less_than_r_squared(ols_results):
    assert ols_results['adj_r_squared'] < ols_results['r_squared'], (
        "Adjusted R-squared should be strictly less than R-squared"
    )


def test_adj_r_squared_positive(ols_results):
    assert ols_results['adj_r_squared'] > 0


# ── 6. Coefficient table ──────────────────────────────────────────────────

def test_coefficients_has_4_entries(ols_results):
    assert len(ols_results['coefficients']) == 4, (
        f"Expected 4 coefficient entries, got {len(ols_results['coefficients'])}"
    )


def test_p_values_has_4_entries(ols_results):
    assert len(ols_results['p_values']) == 4, (
        f"Expected 4 p-value entries, got {len(ols_results['p_values'])}"
    )


def test_coefficients_and_p_values_same_keys(ols_results):
    assert set(ols_results['coefficients'].keys()) == set(ols_results['p_values'].keys())


def test_coefficients_are_finite_floats(ols_results):
    for name, val in ols_results['coefficients'].items():
        assert isinstance(val, (int, float)), f"{name} is not numeric"
        assert math.isfinite(val), f"{name} coefficient is not finite: {val}"


def test_p_values_in_0_1(ols_results):
    for name, val in ols_results['p_values'].items():
        assert 0.0 <= val <= 1.0, f"p-value for {name} out of [0,1]: {val}"


# ── 7. Shapiro-Wilk fields ────────────────────────────────────────────────

def test_shapiro_stat_is_finite(ols_results):
    assert math.isfinite(ols_results['shapiro_stat'])


def test_shapiro_p_in_0_1(ols_results):
    assert 0.0 <= ols_results['shapiro_p'] <= 1.0


def test_shapiro_normal_is_bool(ols_results):
    assert isinstance(ols_results['shapiro_normal'], bool)


def test_shapiro_normal_consistent_with_p(ols_results):
    expected = ols_results['shapiro_p'] >= 0.05
    assert ols_results['shapiro_normal'] == expected, (
        f"shapiro_normal={ols_results['shapiro_normal']} inconsistent with "
        f"shapiro_p={ols_results['shapiro_p']}"
    )


# ── 8. Breusch-Pagan fields ───────────────────────────────────────────────

def test_bp_stat_is_finite_and_nonneg(ols_results):
    assert math.isfinite(ols_results['bp_stat'])
    assert ols_results['bp_stat'] >= 0.0


def test_bp_p_in_0_1(ols_results):
    assert 0.0 <= ols_results['bp_p'] <= 1.0


def test_bp_homoscedastic_is_bool(ols_results):
    assert isinstance(ols_results['bp_homoscedastic'], bool)


def test_bp_homoscedastic_consistent_with_p(ols_results):
    expected = ols_results['bp_p'] >= 0.05
    assert ols_results['bp_homoscedastic'] == expected, (
        f"bp_homoscedastic={ols_results['bp_homoscedastic']} inconsistent with "
        f"bp_p={ols_results['bp_p']}"
    )


# ── 9. Durbin-Watson fields ───────────────────────────────────────────────

def test_durbin_watson_in_0_4(ols_results):
    assert 0.0 < ols_results['durbin_watson'] < 4.0, (
        f"Durbin-Watson={ols_results['durbin_watson']} outside (0, 4)"
    )


def test_dw_independent_is_bool(ols_results):
    assert isinstance(ols_results['dw_independent'], bool)


def test_dw_independent_consistent_with_stat(ols_results):
    expected = 1.5 <= ols_results['durbin_watson'] <= 2.5
    assert ols_results['dw_independent'] == expected, (
        f"dw_independent={ols_results['dw_independent']} inconsistent with "
        f"durbin_watson={ols_results['durbin_watson']}"
    )


# ── 10. Determinism — running twice gives same JSON ───────────────────────


# ── 11. All float fields are finite ───────────────────────────────────────

def test_all_scalar_floats_are_finite(ols_results):
    float_keys = [
        'r_squared', 'adj_r_squared',
        'shapiro_stat', 'shapiro_p',
        'bp_stat', 'bp_p',
        'durbin_watson',
    ]
    for key in float_keys:
        val = ols_results[key]
        assert math.isfinite(val), f"{key}={val} is not finite"
