import json
import pandas as pd
import pytest
from pathlib import Path

GT_PATH = Path("tests/.ground_truth_summary.json")


@pytest.fixture(scope="module")
def ground_truth():
    return json.load(open(GT_PATH))


def test_analytics_csv_exists():
    assert Path("output/analytics.csv").exists(), "analytics.csv not found"


def test_required_columns():
    df = pd.read_csv("output/analytics.csv")
    required = {"user_id", "order_id", "product_id", "amount", "discount",
                "total_with_discount", "created_at", "rating"}
    missing = required - set(df.columns)
    assert not missing, f"Missing columns: {missing}"


def test_row_count(ground_truth):
    df = pd.read_csv("output/analytics.csv")
    assert len(df) == ground_truth["n_rows"], \
        f"Expected {ground_truth['n_rows']} rows, got {len(df)}"


def test_no_incomplete_orders():
    df = pd.read_csv("output/analytics.csv")
    if "status" in df.columns:
        statuses = df["status"].unique()
        assert all(s == "completed" for s in statuses), \
            f"Found non-completed statuses: {statuses}"


def test_summary_json(ground_truth):
    assert Path("output/summary.json").exists(), "summary.json not found"
    summary = json.load(open("output/summary.json"))
    assert summary["n_rows"] == ground_truth["n_rows"], \
        f"n_rows: expected {ground_truth['n_rows']}, got {summary['n_rows']}"
    assert summary["n_users"] == ground_truth["n_users"], \
        f"n_users: expected {ground_truth['n_users']}, got {summary['n_users']}"
    assert abs(summary["total_revenue"] - ground_truth["total_revenue"]) < 0.01, \
        f"total_revenue: expected {ground_truth['total_revenue']}, got {summary['total_revenue']}"
    assert abs(summary["avg_rating"] - ground_truth["avg_rating"]) < 0.01, \
        f"avg_rating: expected {ground_truth['avg_rating']}, got {summary['avg_rating']}"
