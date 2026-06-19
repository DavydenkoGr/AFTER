import sqlite3
import os
import pytest


@pytest.fixture(scope="module")
def db_conn():
    conn = sqlite3.connect("output/mart.db")
    conn.row_factory = sqlite3.Row
    yield conn
    conn.close()


def test_mart_db_file_exists():
    assert os.path.isfile("output/mart.db"), "mart.db was not created"


def test_top_products_table_exists(db_conn):
    tables = db_conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='top_products'"
    ).fetchall()
    assert len(tables) == 1, "top_products table not found in mart.db"


def test_table_has_correct_columns(db_conn):
    info = db_conn.execute("PRAGMA table_info(top_products)").fetchall()
    col_names = {row["name"] for row in info}
    expected = {"category", "product_id", "product_name", "total_revenue", "revenue_rank"}
    assert expected == col_names, f"Column mismatch: {col_names}"


def test_at_most_3_products_per_category(db_conn):
    rows = db_conn.execute(
        "SELECT category, COUNT(*) AS cnt FROM top_products GROUP BY category"
    ).fetchall()
    for row in rows:
        assert row["cnt"] <= 3, f"Category {row['category']} has {row['cnt']} rows (max 3)"


def test_rank_values_start_at_1(db_conn):
    rows = db_conn.execute(
        "SELECT category, MIN(revenue_rank) AS min_rank FROM top_products GROUP BY category"
    ).fetchall()
    for row in rows:
        assert row["min_rank"] == 1, f"Category {row['category']} min rank is {row['min_rank']}, expected 1"


def test_rank_values_are_consecutive(db_conn):
    categories = db_conn.execute(
        "SELECT DISTINCT category FROM top_products"
    ).fetchall()
    for cat_row in categories:
        cat = cat_row["category"]
        ranks = db_conn.execute(
            "SELECT revenue_rank FROM top_products WHERE category=? ORDER BY revenue_rank",
            (cat,)
        ).fetchall()
        rank_list = [r["revenue_rank"] for r in ranks]
        expected = list(range(1, len(rank_list) + 1))
        assert rank_list == expected, f"Non-consecutive ranks in {cat}: {rank_list}"


def test_revenue_rank_1_has_highest_revenue(db_conn):
    categories = db_conn.execute(
        "SELECT DISTINCT category FROM top_products"
    ).fetchall()
    for cat_row in categories:
        cat = cat_row["category"]
        rows = db_conn.execute(
            "SELECT revenue_rank, total_revenue FROM top_products WHERE category=? ORDER BY revenue_rank",
            (cat,)
        ).fetchall()
        revenues = [r["total_revenue"] for r in rows]
        assert revenues == sorted(revenues, reverse=True), \
            f"Revenues not descending by rank in {cat}: {revenues}"


def test_all_expected_categories_present(db_conn):
    cats = {row["category"] for row in db_conn.execute("SELECT DISTINCT category FROM top_products").fetchall()}
    expected_cats = {"Electronics", "Clothing", "Books", "HomeGoods", "Sports"}
    assert expected_cats == cats, f"Missing or extra categories: {cats}"


def test_total_revenue_is_positive(db_conn):
    rows = db_conn.execute("SELECT total_revenue FROM top_products").fetchall()
    for row in rows:
        assert row["total_revenue"] > 0, f"Non-positive revenue found: {row['total_revenue']}"


def test_total_revenue_is_float(db_conn):
    rows = db_conn.execute("SELECT total_revenue FROM top_products").fetchall()
    for row in rows:
        assert isinstance(row["total_revenue"], float), \
            f"total_revenue should be float, got {type(row['total_revenue'])}"


def test_product_name_not_null(db_conn):
    rows = db_conn.execute(
        "SELECT * FROM top_products WHERE product_name IS NULL OR product_name = ''"
    ).fetchall()
    assert len(rows) == 0, "Some rows have null or empty product_name"


def test_product_id_not_null(db_conn):
    rows = db_conn.execute(
        "SELECT * FROM top_products WHERE product_id IS NULL OR product_id = ''"
    ).fetchall()
    assert len(rows) == 0, "Some rows have null or empty product_id"


def test_ordering_by_category_then_rank(db_conn):
    rows = db_conn.execute(
        "SELECT category, revenue_rank FROM top_products"
    ).fetchall()
    pairs = [(r["category"], r["revenue_rank"]) for r in rows]
    assert pairs == sorted(pairs, key=lambda x: (x[0], x[1])), \
        "Rows are not ordered by category ASC, revenue_rank ASC"


def test_electronics_has_3_products(db_conn):
    count = db_conn.execute(
        "SELECT COUNT(*) AS cnt FROM top_products WHERE category='Electronics'"
    ).fetchone()["cnt"]
    assert count == 3, f"Electronics should have 3 products, got {count}"


def test_sports_has_3_products(db_conn):
    count = db_conn.execute(
        "SELECT COUNT(*) AS cnt FROM top_products WHERE category='Sports'"
    ).fetchone()["cnt"]
    assert count == 3, f"Sports should have 3 products, got {count}"


def test_homegoods_has_3_products(db_conn):
    # HomeGoods has exactly 3 products in the CSV, so all 3 should appear
    count = db_conn.execute(
        "SELECT COUNT(*) AS cnt FROM top_products WHERE category='HomeGoods'"
    ).fetchone()["cnt"]
    assert count == 3, f"HomeGoods should have 3 products, got {count}"


def test_revenue_matches_manual_calculation():
    """Verify total_revenue in mart matches manual calculation from CSV."""
    import csv
    from collections import defaultdict

    revenue_map = defaultdict(float)
    name_map = {}
    with open("environment/data/sales.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = (row["category"], row["product_id"])
            revenue_map[key] += int(row["quantity"]) * float(row["unit_price"])
            name_map[key] = row["product_name"]

    conn = sqlite3.connect("output/mart.db")
    conn.row_factory = sqlite3.Row
    mart_rows = conn.execute("SELECT category, product_id, total_revenue FROM top_products").fetchall()
    conn.close()

    for row in mart_rows:
        key = (row["category"], row["product_id"])
        expected = revenue_map[key]
        actual = row["total_revenue"]
        assert abs(actual - expected) < 0.01, \
            f"Revenue mismatch for {key}: expected {expected:.2f}, got {actual:.2f}"


def test_no_duplicate_product_per_category(db_conn):
    rows = db_conn.execute(
        "SELECT category, product_id, COUNT(*) AS cnt "
        "FROM top_products GROUP BY category, product_id HAVING cnt > 1"
    ).fetchall()
    assert len(rows) == 0, f"Duplicate (category, product_id) pairs found: {rows}"
