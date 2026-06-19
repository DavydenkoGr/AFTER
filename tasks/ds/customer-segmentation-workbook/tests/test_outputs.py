import pytest
from openpyxl import load_workbook
import os

OUTPUT_FILE = "output/segmentation_profiles.xlsx"


@pytest.fixture(scope="module")
def wb():
    wb = load_workbook(OUTPUT_FILE, data_only=False)
    yield wb
    wb.close()


@pytest.fixture(scope="module")
def wb_data():
    wb = load_workbook(OUTPUT_FILE, data_only=True)
    yield wb
    wb.close()


# ── File existence ────────────────────────────────────────────────────────────

def test_output_file_exists():
    assert os.path.isfile(OUTPUT_FILE), "segmentation_profiles.xlsx not found"


# ── Sheet structure ───────────────────────────────────────────────────────────

def test_exactly_two_sheets(wb):
    assert len(wb.sheetnames) == 2


def test_sheet_names_and_order(wb):
    assert wb.sheetnames[0] == "Profiles"
    assert wb.sheetnames[1] == "RawData"


# ── Profiles sheet: headers ───────────────────────────────────────────────────

def test_profiles_header_row(wb):
    ws = wb["Profiles"]
    expected = ["Cluster", "Count", "AvgAge", "AvgAnnualSpend",
                "AvgVisitFrequency", "AvgSatisfactionScore"]
    actual = [ws.cell(1, c).value for c in range(1, 7)]
    assert actual == expected


# ── Profiles sheet: data rows ─────────────────────────────────────────────────

def test_profiles_has_four_data_rows(wb):
    ws = wb["Profiles"]
    # rows 2-5 should have cluster labels 0,1,2,3
    cluster_vals = [ws.cell(r, 1).value for r in range(2, 6)]
    assert sorted(cluster_vals) == [0, 1, 2, 3]


def test_profiles_cluster_labels_sorted(wb):
    ws = wb["Profiles"]
    cluster_vals = [ws.cell(r, 1).value for r in range(2, 6)]
    assert cluster_vals == sorted(cluster_vals)


def test_profiles_count_column_positive_integers(wb):
    ws = wb["Profiles"]
    counts = [ws.cell(r, 2).value for r in range(2, 6)]
    assert all(isinstance(c, int) and c > 0 for c in counts)


def test_profiles_counts_sum_to_200(wb):
    ws = wb["Profiles"]
    counts = [ws.cell(r, 2).value for r in range(2, 6)]
    assert sum(counts) == 200


def test_profiles_numeric_values_are_numbers(wb):
    ws = wb["Profiles"]
    for row in range(2, 6):
        for col in range(3, 7):  # AvgAge through AvgSatisfactionScore
            val = ws.cell(row, col).value
            assert isinstance(val, (int, float)), (
                f"Cell ({row},{col}) is {type(val)}, expected numeric"
            )


def test_profiles_avg_age_in_range(wb):
    ws = wb["Profiles"]
    for row in range(2, 6):
        val = ws.cell(row, 3).value
        assert 18 <= val <= 80, f"AvgAge {val} out of range"


def test_profiles_avg_spend_in_range(wb):
    ws = wb["Profiles"]
    for row in range(2, 6):
        val = ws.cell(row, 4).value
        assert 500 <= val <= 15000, f"AvgAnnualSpend {val} out of range"


def test_profiles_avg_satisfaction_in_range(wb):
    ws = wb["Profiles"]
    for row in range(2, 6):
        val = ws.cell(row, 6).value
        assert 1.0 <= val <= 5.0, f"AvgSatisfactionScore {val} out of range"


# ── Excel Table presence and structure ────────────────────────────────────────

def test_profiles_table_exists(wb):
    ws = wb["Profiles"]
    assert "ClusterProfiles" in ws.tables, (
        f"Table 'ClusterProfiles' not found; tables={list(ws.tables.keys())}"
    )


def test_profiles_table_ref(wb):
    ws = wb["Profiles"]
    tbl = ws.tables["ClusterProfiles"]
    assert tbl.ref == "A1:F5", f"Expected ref A1:F5, got {tbl.ref}"


def test_profiles_table_display_name(wb):
    ws = wb["Profiles"]
    tbl = ws.tables["ClusterProfiles"]
    assert tbl.displayName == "ClusterProfiles"


def test_profiles_table_totals_row_enabled(wb):
    ws = wb["Profiles"]
    tbl = ws.tables["ClusterProfiles"]
    # totalsRowCount should be 1 or totalsRowShown should be truthy
    has_totals = (getattr(tbl, 'totalsRowCount', 0) == 1 or
                  getattr(tbl, 'totalsRowShown', False))
    assert has_totals, "Totals row not enabled on table"


def test_profiles_table_column_names(wb):
    ws = wb["Profiles"]
    tbl = ws.tables["ClusterProfiles"]
    col_names = [tc.name for tc in tbl.tableColumns]
    expected = ["Cluster", "Count", "AvgAge", "AvgAnnualSpend",
                "AvgVisitFrequency", "AvgSatisfactionScore"]
    assert col_names == expected, f"Column names mismatch: {col_names}"


def test_profiles_table_totals_functions(wb):
    ws = wb["Profiles"]
    tbl = ws.tables["ClusterProfiles"]
    # Map column name -> totalsRowFunction
    func_map = {tc.name: tc.totalsRowFunction for tc in tbl.tableColumns}
    # Numeric columns should have 'average'
    for col in ["AvgAge", "AvgAnnualSpend", "AvgVisitFrequency", "AvgSatisfactionScore"]:
        assert func_map.get(col) == "average", (
            f"Column {col} totalsRowFunction={func_map.get(col)!r}, expected 'average'"
        )
    # Count column should have 'count'
    assert func_map.get("Count") == "count", (
        f"Count column totalsRowFunction={func_map.get('Count')!r}, expected 'count'"
    )


# ── RawData sheet ─────────────────────────────────────────────────────────────

def test_rawdata_header_row(wb):
    ws = wb["RawData"]
    expected = ["CustomerID", "age", "annual_spend",
                "visit_frequency", "satisfaction_score", "Cluster"]
    actual = [ws.cell(1, c).value for c in range(1, 7)]
    assert actual == expected


def test_rawdata_row_count(wb):
    ws = wb["RawData"]
    # header + 200 data rows
    assert ws.max_row == 201, f"Expected 201 rows, got {ws.max_row}"


def test_rawdata_customer_ids(wb):
    ws = wb["RawData"]
    ids = [ws.cell(r, 1).value for r in range(2, 202)]
    assert ids == list(range(1, 201))


def test_rawdata_cluster_labels_valid(wb):
    ws = wb["RawData"]
    clusters = [ws.cell(r, 6).value for r in range(2, 202)]
    assert all(c in {0, 1, 2, 3} for c in clusters), (
        "Some cluster labels are outside {0,1,2,3}"
    )
    assert set(clusters) == {0, 1, 2, 3}, "Not all 4 clusters represented"


def test_rawdata_age_values_in_range(wb):
    ws = wb["RawData"]
    ages = [ws.cell(r, 2).value for r in range(2, 202)]
    assert all(18 <= a <= 80 for a in ages), "Some age values out of [18,80]"


def test_rawdata_spend_values_in_range(wb):
    ws = wb["RawData"]
    spends = [ws.cell(r, 3).value for r in range(2, 202)]
    assert all(500 <= s <= 15000 for s in spends), "Some spend values out of range"


def test_rawdata_satisfaction_in_range(wb):
    ws = wb["RawData"]
    sats = [ws.cell(r, 5).value for r in range(2, 202)]
    assert all(1.0 <= s <= 5.0 for s in sats), "Some satisfaction scores out of range"


def test_rawdata_cluster_counts_match_profiles(wb):
    ws_raw = wb["RawData"]
    ws_prof = wb["Profiles"]
    # Count from RawData
    from collections import Counter
    raw_clusters = [ws_raw.cell(r, 6).value for r in range(2, 202)]
    raw_counts = Counter(raw_clusters)
    # Compare with Profiles sheet
    for row in range(2, 6):
        cluster_id = ws_prof.cell(row, 1).value
        profile_count = ws_prof.cell(row, 2).value
        assert raw_counts[cluster_id] == profile_count, (
            f"Cluster {cluster_id}: RawData count={raw_counts[cluster_id]}, "
            f"Profiles count={profile_count}"
        )
