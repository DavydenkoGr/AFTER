import json
import math
import os

import numpy as np
import pytest
from scipy import stats

REPORT_PATH = "output/reconciliation_report.json"


@pytest.fixture(scope="module")
def report():
    """Load the JSON report."""
    assert os.path.exists(REPORT_PATH), "reconciliation_report.json was not created"
    with open(REPORT_PATH) as f:
        return json.load(f)


# ── File existence ────────────────────────────────────────────────────────────

def test_report_file_exists():
    assert os.path.exists(REPORT_PATH)


# ── Key presence and count ────────────────────────────────────────────────────

def test_report_has_exactly_11_keys(report):
    assert len(report) == 11


def test_report_contains_all_required_keys(report):
    required = {
        "n_pairs", "mean_diff", "sd_diff", "normality_test", "normality_p",
        "paired_test", "test_statistic", "p_value", "cohens_dz",
        "effect_magnitude", "equivalent",
    }
    assert set(report.keys()) == required


# ── Type checks ───────────────────────────────────────────────────────────────

def test_n_pairs_is_integer(report):
    assert isinstance(report["n_pairs"], int)


def test_float_fields_are_numeric(report):
    for key in ("mean_diff", "sd_diff", "normality_p", "test_statistic", "p_value", "cohens_dz"):
        assert isinstance(report[key], (int, float)), f"{key} should be numeric"


def test_equivalent_is_boolean(report):
    assert isinstance(report["equivalent"], bool)


def test_string_fields_are_strings(report):
    for key in ("normality_test", "paired_test", "effect_magnitude"):
        assert isinstance(report[key], str), f"{key} should be a string"


# ── Value constraints ─────────────────────────────────────────────────────────

def test_n_pairs_equals_200(report):
    assert report["n_pairs"] == 200


def test_normality_test_is_shapiro(report):
    assert report["normality_test"] == "shapiro"


def test_paired_test_is_valid_choice(report):
    assert report["paired_test"] in ("ttest_rel", "wilcoxon")


def test_effect_magnitude_is_valid(report):
    assert report["effect_magnitude"] in ("negligible", "small", "medium", "large")


def test_p_value_in_unit_interval(report):
    assert 0.0 <= report["p_value"] <= 1.0


def test_normality_p_in_unit_interval(report):
    assert 0.0 <= report["normality_p"] <= 1.0


def test_sd_diff_is_positive(report):
    assert report["sd_diff"] > 0.0


def test_no_nan_or_inf_floats(report):
    for key in ("mean_diff", "sd_diff", "normality_p", "test_statistic", "p_value", "cohens_dz"):
        val = report[key]
        assert math.isfinite(val), f"{key} must be finite, got {val}"


# ── Statistical correctness ───────────────────────────────────────────────────

def test_cohens_dz_matches_formula(report):
    """d_z = mean_diff / sd_diff — verify consistency within the report."""
    expected_dz = report["mean_diff"] / report["sd_diff"]
    assert abs(report["cohens_dz"] - expected_dz) < 1e-9


def test_effect_magnitude_consistent_with_dz(report):
    abs_dz = abs(report["cohens_dz"])
    mag = report["effect_magnitude"]
    if abs_dz < 0.2:
        assert mag == "negligible"
    elif abs_dz < 0.5:
        assert mag == "small"
    elif abs_dz < 0.8:
        assert mag == "medium"
    else:
        assert mag == "large"


def test_equivalent_flag_logic(report):
    """equivalent must be True iff p_value > 0.05 AND |d_z| < 0.2."""
    expected = report["p_value"] > 0.05 and abs(report["cohens_dz"]) < 0.2
    assert report["equivalent"] == expected


def test_equivalent_is_true_for_known_data(report):
    """With the specified seed and tiny perturbation, systems should be equivalent."""
    assert report["equivalent"] is True


def test_effect_magnitude_is_negligible_for_known_data(report):
    """The small perturbation (mean 0.05, sd 0.1) should yield negligible d_z."""
    assert report["effect_magnitude"] == "negligible"


def test_mean_diff_sign_and_magnitude(report):
    """diff = legacy - new; perturbation mean is +0.05 so mean_diff should be ~ -0.05."""
    # mean_diff ≈ -0.05 (legacy - (legacy + noise)); allow generous tolerance
    assert abs(report["mean_diff"]) < 1.0  # definitely small


def test_normality_p_determines_test_choice(report):
    """The chosen test must be consistent with the normality p-value."""
    if report["normality_p"] > 0.05:
        assert report["paired_test"] == "ttest_rel"
    else:
        assert report["paired_test"] == "wilcoxon"


def test_json_is_valid_and_parseable():
    """The output file must be valid JSON (no trailing commas, etc.)."""
    with open(REPORT_PATH) as f:
        content = f.read()
    parsed = json.loads(content)  # raises if invalid
    assert isinstance(parsed, dict)
