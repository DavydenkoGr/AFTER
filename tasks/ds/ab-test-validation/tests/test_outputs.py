"""Artifact-based tests for A/B test statistical report output."""

import json
from pathlib import Path

TASK_ROOT = Path(__file__).resolve().parents[1]
REPORT = TASK_ROOT / "output/ab_test_report.json"
SCENARIOS = TASK_ROOT / "environment/data/test_scenarios.json"


def report() -> dict:
    return json.loads(REPORT.read_text(encoding="utf-8"))


def test_report_artifact_exists_and_is_json_object():
    assert REPORT.exists()
    assert isinstance(report(), dict)


def test_report_has_required_schema():
    data = report()
    assert set(data) == {
        "test_name",
        "test_statistic",
        "p_value",
        "effect_size",
        "effect_size_name",
        "assumptions_met",
        "assumptions_details",
    }
    assert set(data["assumptions_details"]) == {
        "normality_control",
        "normality_treatment",
        "equal_variances",
    }


def test_numeric_values_are_finite_and_in_range():
    data = report()
    assert isinstance(data["test_statistic"], (int, float))
    assert isinstance(data["p_value"], (int, float))
    assert 0.0 <= data["p_value"] <= 1.0
    assert isinstance(data["effect_size"], (int, float))


def test_test_and_effect_size_names_are_supported():
    data = report()
    assert data["test_name"] in {"Student's t-test", "Welch's t-test", "Mann-Whitney U test", "Chi-square test"}
    assert data["effect_size_name"] in {"Cohen's d", "Cliff's delta", "Cramer's V"}


def test_assumption_flags_are_bool_or_null():
    data = report()
    assert isinstance(data["assumptions_met"], bool)
    for value in data["assumptions_details"].values():
        assert value is None or isinstance(value, bool)


def test_generated_scenarios_fixture_is_available():
    scenarios = json.loads(SCENARIOS.read_text(encoding="utf-8"))
    assert {"normal_equal_var", "skewed_distributions", "categorical_2x2"} <= set(scenarios)
