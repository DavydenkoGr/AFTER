#!/usr/bin/env python3
"""Tests for the feature importance extraction solution."""

import os
import json
import pytest
import pandas as pd


@pytest.fixture(scope="module")
def output_df():
    return pd.read_csv("output/top10_features.csv")


@pytest.fixture(scope="module")
def ground_truth():
    with open("tests/.ground_truth.json") as f:
        return json.load(f)  # list of [feature, importance] sorted desc


def test_output_file_exists():
    assert os.path.exists("output/top10_features.csv"), "top10_features.csv not created"


def test_output_has_exactly_10_rows(output_df):
    assert len(output_df) == 10, f"Expected 10 rows, got {len(output_df)}"


def test_output_has_feature_column(output_df):
    assert "Feature" in output_df.columns, "Missing 'Feature' column"


def test_output_has_importance_column(output_df):
    assert "Importance" in output_df.columns, "Missing 'Importance' column"


def test_importance_column_is_float(output_df):
    assert pd.api.types.is_float_dtype(output_df["Importance"]), (
        f"Importance dtype is {output_df['Importance'].dtype}, expected float"
    )


def test_importance_values_are_positive(output_df):
    assert (output_df["Importance"] > 0).all(), "All importance scores should be positive"


def test_importance_sorted_descending(output_df):
    scores = output_df["Importance"].tolist()
    assert scores == sorted(scores, reverse=True), (
        "Importance scores are not sorted in descending order"
    )


def test_no_null_features(output_df):
    assert output_df["Feature"].notna().all(), "Feature column contains nulls"


def test_no_null_importance(output_df):
    assert output_df["Importance"].notna().all(), "Importance column contains nulls"


def test_feature_names_are_strings(output_df):
    assert output_df["Feature"].dtype == object, "Feature column should be string/object dtype"


def test_no_empty_feature_names(output_df):
    assert (output_df["Feature"].str.strip() != "").all(), (
        "Feature column contains empty strings"
    )


def test_top_feature_matches_ground_truth(output_df, ground_truth):
    top_feature_actual = output_df.iloc[0]["Feature"]
    top_feature_expected = ground_truth[0][0]
    assert top_feature_actual == top_feature_expected, (
        f"Top feature: expected '{top_feature_expected}', got '{top_feature_actual}'"
    )


def test_top10_features_match_ground_truth(output_df, ground_truth):
    actual_features = output_df["Feature"].tolist()
    expected_features = [item[0] for item in ground_truth[:10]]
    assert actual_features == expected_features, (
        f"Top 10 features mismatch.\nExpected: {expected_features}\nActual: {actual_features}"
    )


def test_top10_importance_scores_match_ground_truth(output_df, ground_truth):
    actual_scores = output_df["Importance"].tolist()
    expected_scores = [item[1] for item in ground_truth[:10]]
    for i, (actual, expected) in enumerate(zip(actual_scores, expected_scores)):
        assert abs(actual - expected) < 1e-6, (
            f"Row {i}: importance mismatch. Expected {expected}, got {actual}"
        )


def test_no_footnote_rows_in_output(output_df):
    # Footnote rows would have non-numeric importance or empty feature
    # Since importance is float dtype, non-numeric rows would be NaN (already checked)
    # Additionally check no feature looks like a footnote
    for feat in output_df["Feature"]:
        assert not feat.startswith("Note:"), f"Footnote row found: {feat}"
        assert not feat.startswith("*"), f"Footnote row found: {feat}"


def test_importance_scores_sum_less_than_1(output_df):
    # Top 10 out of 20 features, normalized; sum should be < 1
    total = output_df["Importance"].sum()
    assert total < 1.0, f"Sum of top-10 importances {total} should be < 1.0"


def test_importance_scores_sum_greater_than_zero(output_df):
    total = output_df["Importance"].sum()
    assert total > 0.0, "Sum of importance scores should be positive"


def test_csv_is_valid_csv():
    # Verify the file can be re-read cleanly
    df = pd.read_csv("output/top10_features.csv")
    assert df is not None
    assert len(df) == 10


def test_no_duplicate_features(output_df):
    assert output_df["Feature"].nunique() == 10, (
        "There should be 10 unique features in the output"
    )


def test_highest_importance_is_max_in_full_table(output_df, ground_truth):
    # The highest importance in top10 should equal the global maximum
    global_max = max(item[1] for item in ground_truth)
    top_importance = output_df.iloc[0]["Importance"]
    assert abs(top_importance - global_max) < 1e-6, (
        f"Top importance {top_importance} != global max {global_max}"
    )
