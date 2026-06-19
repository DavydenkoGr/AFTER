import json
import math
import re
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def outputs():
    flags = json.loads(Path("output/drift_flags.json").read_text())
    summary = json.loads(Path("output/drift_summary.json").read_text())
    return {"flags": flags, "summary": summary}


# ── Tests ─────────────────────────────────────────────────────────────────────

def test_drift_flags_file_exists():
    assert Path("output/drift_flags.json").exists()


def test_drift_summary_file_exists():
    assert Path("output/drift_summary.json").exists()


def test_drift_flags_is_list(outputs):
    assert isinstance(outputs["flags"], list)


def test_drift_summary_is_dict(outputs):
    assert isinstance(outputs["summary"], dict)


def test_summary_has_exactly_six_teams(outputs):
    assert len(outputs["summary"]) == 6


def test_summary_contains_all_expected_teams(outputs):
    expected = {"team_A", "team_B", "team_C", "team_D", "team_E", "team_F"}
    assert set(outputs["summary"].keys()) == expected


def test_stable_teams_not_drifted(outputs):
    summary = outputs["summary"]
    for team in ("team_A", "team_B", "team_C"):
        assert summary[team]["drifted"] is False, (
            f"{team} should be stable but is marked drifted"
        )


def test_drifting_teams_are_flagged(outputs):
    summary = outputs["summary"]
    for team in ("team_D", "team_E", "team_F"):
        assert summary[team]["drifted"] is True, (
            f"{team} should be drifted but is not flagged"
        )


def test_stable_teams_have_zero_flagged_count(outputs):
    summary = outputs["summary"]
    for team in ("team_A", "team_B", "team_C"):
        assert summary[team]["recent_flagged_count"] == 0


def test_drifting_teams_have_positive_flagged_count(outputs):
    summary = outputs["summary"]
    for team in ("team_D", "team_E", "team_F"):
        assert summary[team]["recent_flagged_count"] > 0


def test_drifting_teams_have_all_six_recent_sprints_flagged(outputs):
    """Each drifting team has exactly 6 recent sprints, all should be flagged."""
    summary = outputs["summary"]
    for team in ("team_D", "team_E", "team_F"):
        assert summary[team]["recent_flagged_count"] == 6, (
            f"{team} should have all 6 recent sprints flagged, "
            f"got {summary[team]['recent_flagged_count']}"
        )


def test_reconciliation_total_matches(outputs):
    """Sum of per-team flagged counts must equal len(drift_flags)."""
    total_from_summary = sum(
        v["recent_flagged_count"] for v in outputs["summary"].values()
    )
    assert total_from_summary == len(outputs["flags"])


def test_total_flagged_count_is_eighteen(outputs):
    """3 drifting teams x 6 recent sprints = 18 flagged rows total."""
    assert len(outputs["flags"]) == 18


def test_all_flagged_rows_have_required_keys(outputs):
    required = {
        "team_id", "sprint_number", "sprint_start_date",
        "story_points_completed", "historical_median",
        "historical_mad", "deviation", "flagged",
    }
    for row in outputs["flags"]:
        assert required.issubset(row.keys()), (
            f"Missing keys in flagged row: {required - row.keys()}"
        )


def test_all_flagged_rows_have_flagged_true(outputs):
    for row in outputs["flags"]:
        assert row["flagged"] is True


def test_flagged_rows_only_from_recent_window(outputs):
    """All flagged sprints must be sprint 15 or later."""
    for row in outputs["flags"]:
        assert row["sprint_number"] >= 15, (
            f"Sprint {row['sprint_number']} is in historical window but flagged"
        )


def test_flagged_rows_sprint_numbers_in_range(outputs):
    """Flagged sprints must be between 15 and 20 inclusive."""
    for row in outputs["flags"]:
        assert 15 <= row["sprint_number"] <= 20


def test_deviation_exceeds_threshold_for_all_flags(outputs):
    """Every flagged row must have |deviation| > 3.0."""
    for row in outputs["flags"]:
        assert abs(row["deviation"]) > 3.0, (
            f"Flagged row has |deviation|={abs(row['deviation'])} <= 3.0"
        )


def test_deviation_is_large_for_drifting_teams(outputs):
    """Drifting teams should have very large deviations (planted anomaly is extreme)."""
    for row in outputs["flags"]:
        assert abs(row["deviation"]) > 5.0, (
            f"Expected large deviation for {row['team_id']} sprint {row['sprint_number']}, "
            f"got {row['deviation']}"
        )


def test_summary_fields_are_native_python_types(outputs):
    """No numpy scalars should appear in the JSON (json.load returns native types)."""
    for team, info in outputs["summary"].items():
        assert isinstance(info["historical_median"], float)
        assert isinstance(info["historical_mad"], float)
        assert isinstance(info["recent_flagged_count"], int)
        assert isinstance(info["drifted"], bool)


def test_flags_numeric_fields_are_native_float(outputs):
    for row in outputs["flags"]:
        assert isinstance(row["story_points_completed"], float)
        assert isinstance(row["historical_median"], float)
        assert isinstance(row["historical_mad"], float)
        assert isinstance(row["deviation"], float)


def test_historical_mad_is_non_negative(outputs):
    for team, info in outputs["summary"].items():
        assert info["historical_mad"] >= 0.0


def test_sprint_start_date_is_iso_format(outputs):
    iso_pattern = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    for row in outputs["flags"]:
        assert iso_pattern.match(row["sprint_start_date"]), (
            f"Bad date format: {row['sprint_start_date']}"
        )


def test_flagged_team_ids_are_strings(outputs):
    for row in outputs["flags"]:
        assert isinstance(row["team_id"], str)


def test_drifting_teams_appear_in_flags(outputs):
    flagged_teams = {row["team_id"] for row in outputs["flags"]}
    for team in ("team_D", "team_E", "team_F"):
        assert team in flagged_teams, (
            f"{team} expected in drift_flags.json but not found"
        )


def test_stable_teams_absent_from_flags(outputs):
    flagged_teams = {row["team_id"] for row in outputs["flags"]}
    for team in ("team_A", "team_B", "team_C"):
        assert team not in flagged_teams, (
            f"{team} should be stable but appears in drift_flags.json"
        )


def test_summary_drifted_flag_consistent_with_count(outputs):
    """drifted must be True iff recent_flagged_count > 0."""
    for team, info in outputs["summary"].items():
        if info["recent_flagged_count"] > 0:
            assert info["drifted"] is True
        else:
            assert info["drifted"] is False


def test_historical_median_is_finite(outputs):
    for team, info in outputs["summary"].items():
        assert math.isfinite(info["historical_median"])
        assert math.isfinite(info["historical_mad"])


def test_historical_median_is_positive(outputs):
    """Velocity values should be positive story points."""
    for team, info in outputs["summary"].items():
        assert info["historical_median"] > 0.0, (
            f"{team} has non-positive historical median: {info['historical_median']}"
        )


def test_flagged_sprint_numbers_are_integers(outputs):
    for row in outputs["flags"]:
        assert isinstance(row["sprint_number"], int)


def test_each_drifting_team_has_consistent_baseline_in_flags(outputs):
    """All flagged rows for a team must share the same historical_median and historical_mad."""
    from collections import defaultdict
    team_baselines = defaultdict(set)
    for row in outputs["flags"]:
        team_baselines[row["team_id"]].add(
            (row["historical_median"], row["historical_mad"])
        )
    for team, baselines in team_baselines.items():
        assert len(baselines) == 1, (
            f"{team} has inconsistent baselines across flagged rows: {baselines}"
        )


def test_deviation_rounded_to_four_decimal_places(outputs):
    """Deviation values should be rounded to at most 4 decimal places."""
    for row in outputs["flags"]:
        dev = row["deviation"]
        # Check that rounding to 4 places doesn't change the value
        assert round(dev, 4) == dev, (
            f"Deviation {dev} has more than 4 decimal places"
        )
