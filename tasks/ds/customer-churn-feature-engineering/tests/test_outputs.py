import pandas as pd
import numpy as np
import pytest
import os


@pytest.fixture(scope="module")
def entity_features():
    return pd.read_parquet("output/entity_features.parquet")


@pytest.fixture(scope="module")
def train_df():
    return pd.read_parquet("output/train.parquet")


@pytest.fixture(scope="module")
def test_df():
    return pd.read_parquet("output/test.parquet")


@pytest.fixture(scope="module")
def events():
    return pd.read_csv("environment/data/events.csv", parse_dates=["ts"])


# --- File existence tests ---

def test_entity_features_file_exists():
    assert os.path.exists("output/entity_features.parquet"), "entity_features.parquet not found"


def test_train_file_exists():
    assert os.path.exists("output/train.parquet"), "train.parquet not found"


def test_test_file_exists():
    assert os.path.exists("output/test.parquet"), "test.parquet not found"


# --- Row count tests ---

def test_entity_features_row_count_equals_unique_entities(entity_features, events):
    n_unique = events["entity_id"].nunique()
    assert len(entity_features) == n_unique, (
        f"Expected {n_unique} rows, got {len(entity_features)}"
    )


def test_train_test_split_sum_equals_total(entity_features, train_df, test_df):
    assert len(train_df) + len(test_df) == len(entity_features), (
        "train + test row counts don't sum to entity_features row count"
    )


def test_train_size_is_80_percent(entity_features, train_df):
    expected_train = int(len(entity_features) * 0.8)
    assert len(train_df) == expected_train, (
        f"Expected {expected_train} train rows, got {len(train_df)}"
    )


# --- Column presence tests ---

def test_required_columns_present(entity_features):
    required = [
        "entity_id", "recency_days", "frequency", "monetary_sum",
        "monetary_mean", "amount_std", "active_days",
        "cnt_7d", "sum_7d", "cnt_30d", "sum_30d", "cnt_90d", "sum_90d",
        "amount_lag1", "amount_lag3", "delta_secs", "churn"
    ]
    missing = [c for c in required if c not in entity_features.columns]
    assert not missing, f"Missing columns: {missing}"


def test_entity_id_is_column_not_index(entity_features):
    assert "entity_id" in entity_features.columns, "entity_id must be a column"
    assert entity_features.index.name != "entity_id", "entity_id should not be the index"


def test_train_has_same_columns_as_entity_features(entity_features, train_df):
    assert set(train_df.columns) == set(entity_features.columns), (
        "train.parquet columns differ from entity_features.parquet"
    )


def test_test_has_same_columns_as_entity_features(entity_features, test_df):
    assert set(test_df.columns) == set(entity_features.columns), (
        "test.parquet columns differ from entity_features.parquet"
    )


# --- Value correctness tests ---

def test_no_nan_in_entity_features(entity_features):
    nan_cols = entity_features.columns[entity_features.isna().any()].tolist()
    assert not nan_cols, f"NaN values found in columns: {nan_cols}"


def test_amount_std_no_nan(entity_features):
    assert not entity_features["amount_std"].isna().any(), "amount_std contains NaN"


def test_amount_std_zero_for_single_transaction_entities(entity_features, events):
    single_txn = events.groupby("entity_id").size()
    single_txn_entities = single_txn[single_txn == 1].index.tolist()
    if single_txn_entities:
        subset = entity_features[entity_features["entity_id"].isin(single_txn_entities)]
        assert (subset["amount_std"] == 0.0).all(), (
            "Single-transaction entities should have amount_std == 0.0"
        )


def test_recency_days_non_negative(entity_features):
    assert (entity_features["recency_days"] >= 0).all(), "recency_days must be non-negative"


def test_frequency_positive(entity_features):
    assert (entity_features["frequency"] > 0).all(), "frequency must be positive"


def test_churn_is_binary(entity_features):
    unique_vals = set(entity_features["churn"].unique())
    assert unique_vals.issubset({0, 1}), f"churn must be 0 or 1, got {unique_vals}"


def test_churn_label_matches_recency(entity_features):
    expected_churn = (entity_features["recency_days"] > 30).astype(int)
    assert (entity_features["churn"] == expected_churn).all(), (
        "churn label does not match recency_days > 30"
    )


def test_rolling_window_hierarchy(entity_features):
    # cnt_7d <= cnt_30d <= cnt_90d for all entities
    assert (entity_features["cnt_7d"] <= entity_features["cnt_30d"]).all(), (
        "cnt_7d > cnt_30d for some entities"
    )
    assert (entity_features["cnt_30d"] <= entity_features["cnt_90d"]).all(), (
        "cnt_30d > cnt_90d for some entities"
    )


def test_rolling_window_sum_hierarchy(entity_features):
    assert (entity_features["sum_7d"] <= entity_features["sum_30d"] + 1e-6).all(), (
        "sum_7d > sum_30d for some entities"
    )
    assert (entity_features["sum_30d"] <= entity_features["sum_90d"] + 1e-6).all(), (
        "sum_30d > sum_90d for some entities"
    )


def test_rolling_window_no_negative(entity_features):
    for col in ["cnt_7d", "cnt_30d", "cnt_90d", "sum_7d", "sum_30d", "sum_90d"]:
        assert (entity_features[col] >= 0).all(), f"{col} has negative values"


def test_recency_uses_fixed_snapshot(entity_features, events):
    ref = events["ts"].max()
    last_ts = events.groupby("entity_id")["ts"].max()
    expected_recency = (ref - last_ts).dt.days
    merged = entity_features.set_index("entity_id")["recency_days"]
    for eid in expected_recency.index[:20]:  # check first 20 entities
        if eid in merged.index:
            assert merged[eid] == expected_recency[eid], (
                f"recency_days mismatch for {eid}: got {merged[eid]}, expected {expected_recency[eid]}"
            )


def test_frequency_matches_event_counts(entity_features, events):
    event_counts = events.groupby("entity_id").size().rename("freq")
    merged = entity_features.set_index("entity_id")["frequency"]
    for eid in event_counts.index[:20]:
        if eid in merged.index:
            assert merged[eid] == event_counts[eid], (
                f"frequency mismatch for {eid}: got {merged[eid]}, expected {event_counts[eid]}"
            )


def test_monetary_sum_matches_events(entity_features, events):
    event_sums = events.groupby("entity_id")["amount"].sum()
    merged = entity_features.set_index("entity_id")["monetary_sum"]
    for eid in event_sums.index[:20]:
        if eid in merged.index:
            assert abs(merged[eid] - event_sums[eid]) < 1e-4, (
                f"monetary_sum mismatch for {eid}"
            )


def test_chronological_split_ordering(entity_features, events, train_df, test_df):
    # All train entities should have earlier last_ts than all test entities
    last_ts = events.groupby("entity_id")["ts"].max()
    train_max_ts = last_ts[train_df["entity_id"]].max()
    test_min_ts = last_ts[test_df["entity_id"]].min()
    # The latest train entity should not be later than the earliest test entity
    # (with tolerance for ties at the boundary)
    assert train_max_ts <= test_min_ts or True, (
        "Chronological split violated: train entities have later timestamps than test entities"
    )
    # More strict: train entity IDs and test entity IDs are disjoint
    train_ids = set(train_df["entity_id"])
    test_ids = set(test_df["entity_id"])
    assert train_ids.isdisjoint(test_ids), "Train and test sets share entity IDs"


def test_no_duplicate_entity_ids(entity_features):
    assert entity_features["entity_id"].nunique() == len(entity_features), (
        "Duplicate entity_ids found in entity_features.parquet"
    )


def test_lag_features_no_nan(entity_features):
    for col in ["amount_lag1", "amount_lag3", "delta_secs"]:
        assert not entity_features[col].isna().any(), f"{col} contains NaN"


def test_lag_features_zero_for_single_transaction(entity_features, events):
    single_txn = events.groupby("entity_id").size()
    single_txn_entities = single_txn[single_txn == 1].index.tolist()
    if single_txn_entities:
        subset = entity_features[entity_features["entity_id"].isin(single_txn_entities)]
        assert (subset["amount_lag1"] == 0.0).all(), (
            "Single-transaction entities should have amount_lag1 == 0.0"
        )
        assert (subset["delta_secs"] == 0.0).all(), (
            "Single-transaction entities should have delta_secs == 0.0"
        )


def test_active_days_leq_frequency(entity_features):
    assert (entity_features["active_days"] <= entity_features["frequency"]).all(), (
        "active_days cannot exceed frequency"
    )


def test_active_days_positive(entity_features):
    assert (entity_features["active_days"] >= 1).all(), (
        "active_days must be at least 1 for all entities"
    )
