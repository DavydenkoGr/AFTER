import os
import csv


# ---- Output file existence ----

def test_card_features_csv_exists():
    assert os.path.exists("output/card_features.csv"), "card_features.csv not found"


def test_velocity_chart_png_exists():
    assert os.path.exists("output/velocity_chart.png"), "velocity_chart.png not found"


def test_velocity_report_md_exists():
    assert os.path.exists("output/velocity_report.md"), "velocity_report.md not found"


# ---- card_features.csv structure ----

def load_features():
    rows = []
    with open("output/card_features.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def test_card_features_has_required_columns():
    with open("output/card_features.csv", newline="") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames
    required = {"card_id", "cnt_7d", "sum_7d", "cnt_30d", "sum_30d", "high_risk"}
    assert required.issubset(set(cols)), f"Missing columns: {required - set(cols)}"


def test_card_features_one_row_per_card():
    rows = load_features()
    card_ids = [r["card_id"] for r in rows]
    assert len(card_ids) == len(set(card_ids)), "Duplicate card_ids in card_features.csv"


def test_card_features_matches_input_card_count():
    import pandas as pd
    df = pd.read_csv("environment/data/card_transactions.csv")
    expected_cards = df["card_id"].nunique()
    rows = load_features()
    assert len(rows) == expected_cards, f"Expected {expected_cards} rows, got {len(rows)}"


def test_cnt_7d_non_negative():
    rows = load_features()
    for r in rows:
        assert float(r["cnt_7d"]) >= 0, f"Negative cnt_7d for {r['card_id']}"


def test_cnt_30d_gte_cnt_7d():
    rows = load_features()
    for r in rows:
        assert float(r["cnt_30d"]) >= float(r["cnt_7d"]), (
            f"cnt_30d < cnt_7d for {r['card_id']}: {r['cnt_30d']} < {r['cnt_7d']}"
        )


def test_sum_30d_gte_sum_7d():
    rows = load_features()
    for r in rows:
        assert float(r["sum_30d"]) >= float(r["sum_7d"]) - 1e-6, (
            f"sum_30d < sum_7d for {r['card_id']}"
        )


def test_high_risk_is_boolean_like():
    rows = load_features()
    valid = {"True", "False", "true", "false", "1", "0"}
    for r in rows:
        assert r["high_risk"] in valid, f"Unexpected high_risk value: {r['high_risk']}"


def test_high_risk_cards_above_95th_percentile():
    import numpy as np
    rows = load_features()
    cnt_7d_vals = np.array([float(r["cnt_7d"]) for r in rows])
    threshold = np.percentile(cnt_7d_vals, 95)
    for r in rows:
        val = float(r["cnt_7d"])
        is_hr = r["high_risk"] in {"True", "true", "1"}
        if val > threshold:
            assert is_hr, f"Card {r['card_id']} cnt_7d={val} > threshold={threshold} but not flagged high_risk"
        if not is_hr:
            assert val <= threshold + 1e-9, f"Card {r['card_id']} cnt_7d={val} <= threshold={threshold} but flagged high_risk"


def test_some_cards_are_high_risk():
    rows = load_features()
    high_risk_count = sum(1 for r in rows if r["high_risk"] in {"True", "true", "1"})
    assert high_risk_count > 0, "No high-risk cards found"


# ---- velocity_chart.png ----

def test_chart_is_valid_png():
    with open("output/velocity_chart.png", "rb") as f:
        header = f.read(8)
    # PNG magic bytes
    assert header == b'\x89PNG\r\n\x1a\n', "velocity_chart.png is not a valid PNG"


def test_chart_is_nonempty():
    size = os.path.getsize("output/velocity_chart.png")
    assert size > 1000, f"velocity_chart.png seems too small ({size} bytes)"


# ---- velocity_report.md ----

def load_report():
    with open("output/velocity_report.md") as f:
        return f.read()


def test_report_has_top_level_heading():
    content = load_report()
    assert "# Transaction Velocity Anomaly Report" in content


def test_report_embeds_chart_image():
    content = load_report()
    assert "velocity_chart.png" in content, "Report does not reference velocity_chart.png"


def test_report_has_markdown_table():
    content = load_report()
    lines = content.splitlines()
    table_lines = [l for l in lines if "|" in l]
    assert len(table_lines) >= 7, f"Expected at least 7 table lines, got {len(table_lines)}"


def test_report_contains_total_cards_row():
    content = load_report()
    assert "Total Cards" in content


def test_report_contains_high_risk_cards_row():
    content = load_report()
    assert "High-Risk Cards" in content


def test_report_contains_threshold_row():
    content = load_report()
    assert "95th Pct cnt_7d Threshold" in content or "Threshold" in content


def test_report_contains_mean_cnt_7d_row():
    content = load_report()
    assert "Mean cnt_7d" in content


def test_report_contains_mean_sum_7d_row():
    content = load_report()
    assert "Mean sum_7d" in content


def test_report_table_values_match_features():
    import numpy as np
    rows = load_features()
    total_cards = len(rows)
    high_risk_count = sum(1 for r in rows if r["high_risk"] in {"True", "true", "1"})
    cnt_7d_vals = np.array([float(r["cnt_7d"]) for r in rows])
    threshold = round(float(np.percentile(cnt_7d_vals, 95)), 2)
    mean_cnt = round(float(np.mean(cnt_7d_vals)), 2)
    mean_sum = round(float(np.mean([float(r["sum_7d"]) for r in rows])), 2)

    content = load_report()
    assert str(total_cards) in content, f"Total cards {total_cards} not found in report"
    assert str(high_risk_count) in content, f"High-risk count {high_risk_count} not found in report"
    assert f"{threshold:.2f}" in content, f"Threshold {threshold:.2f} not found in report"
    assert f"{mean_cnt:.2f}" in content, f"Mean cnt_7d {mean_cnt:.2f} not found in report"
    assert f"{mean_sum:.2f}" in content, f"Mean sum_7d {mean_sum:.2f} not found in report"


def test_report_table_has_separator_row():
    content = load_report()
    lines = content.splitlines()
    separator_lines = [l for l in lines if set(l.replace("|", "").replace("-", "").replace(" ", "")) == set()]
    assert len(separator_lines) >= 1, "No separator row found in Markdown table"
