import json
import sqlite3
import os


def load_leaderboard():
    with open("output/leaderboard.json") as f:
        return json.load(f)


def test_leaderboard_json_exists():
    assert os.path.exists("output/leaderboard.json"), "leaderboard.json was not created"


def test_leaderboard_is_valid_json():
    data = load_leaderboard()
    assert isinstance(data, list)


def test_leaderboard_not_empty():
    data = load_leaderboard()
    assert len(data) > 0


def test_each_entry_has_required_keys():
    data = load_leaderboard()
    required_keys = {"player", "category", "score", "rank"}
    for entry in data:
        assert set(entry.keys()) == required_keys, f"Entry missing keys: {entry}"


def test_rank_values_are_positive_integers():
    data = load_leaderboard()
    for entry in data:
        assert isinstance(entry["rank"], int)
        assert entry["rank"] >= 1


def test_score_values_are_integers():
    data = load_leaderboard()
    for entry in data:
        assert isinstance(entry["score"], int)


def test_player_values_are_strings():
    data = load_leaderboard()
    for entry in data:
        assert isinstance(entry["player"], str)
        assert len(entry["player"]) > 0


def test_category_values_are_strings():
    data = load_leaderboard()
    for entry in data:
        assert isinstance(entry["category"], str)
        assert len(entry["category"]) > 0


def test_max_rank_per_category_is_3():
    data = load_leaderboard()
    for entry in data:
        assert entry["rank"] <= 3, f"Rank exceeds 3: {entry}"


def test_ranks_start_at_1_per_category():
    data = load_leaderboard()
    from collections import defaultdict
    cat_ranks = defaultdict(list)
    for entry in data:
        cat_ranks[entry["category"]].append(entry["rank"])
    for cat, ranks in cat_ranks.items():
        assert 1 in ranks, f"Category '{cat}' has no rank-1 entry"


def test_ranks_are_unique_within_category():
    data = load_leaderboard()
    from collections import defaultdict
    cat_ranks = defaultdict(list)
    for entry in data:
        cat_ranks[entry["category"]].append(entry["rank"])
    for cat, ranks in cat_ranks.items():
        assert len(ranks) == len(set(ranks)), f"Duplicate ranks in category '{cat}': {ranks}"


def test_scores_descending_within_category():
    data = load_leaderboard()
    from collections import defaultdict
    cat_entries = defaultdict(list)
    for entry in data:
        cat_entries[entry["category"]].append(entry)
    for cat, entries in cat_entries.items():
        sorted_entries = sorted(entries, key=lambda e: e["rank"])
        scores = [e["score"] for e in sorted_entries]
        assert scores == sorted(scores, reverse=True), (
            f"Scores not descending in category '{cat}': {scores}"
        )


def test_ordered_by_category_then_rank():
    data = load_leaderboard()
    categories = [e["category"] for e in data]
    assert categories == sorted(categories), "Results not sorted by category ascending"
    # Within each category block, ranks must be ascending
    from itertools import groupby
    for cat, group in groupby(data, key=lambda e: e["category"]):
        ranks = [e["rank"] for e in group]
        assert ranks == sorted(ranks), f"Ranks not ascending in category '{cat}'"


def test_all_db_categories_represented():
    con = sqlite3.connect("environment/data/scores.db")
    db_categories = {row[0] for row in con.execute("SELECT DISTINCT category FROM scores").fetchall()}
    con.close()
    data = load_leaderboard()
    result_categories = {e["category"] for e in data}
    assert db_categories == result_categories


def test_correct_number_of_rows_written():
    con = sqlite3.connect("environment/data/scores.db")
    db_categories = [row[0] for row in con.execute("SELECT DISTINCT category FROM scores").fetchall()]
    con.close()
    data = load_leaderboard()
    # Each category contributes at most 3 rows
    assert len(data) <= len(db_categories) * 3
    assert len(data) >= len(db_categories)  # at least 1 per category
