import json
from pathlib import Path

import pyarrow.parquet as pq


OUTPUT_DIR = Path("output/output_partitions")
EVENTS_FILE = Path("environment/data/sample_events.json")
EXPECTED_DATES = {"2024-03-15", "2024-03-16"}


def read_parquet_file(path):
    """Read a single parquet file without triggering dataset schema merging."""
    return pq.ParquetFile(str(path)).read()


# ── Output directory existence ────────────────────────────────────────────────

def test_output_directory_exists():
    assert OUTPUT_DIR.exists(), "output/output_partitions/ directory must exist"


def test_output_directory_is_directory():
    assert OUTPUT_DIR.is_dir(), "output/output_partitions must be a directory, not a file"


# ── Partition subdirectory structure ─────────────────────────────────────────

def test_exactly_two_partition_subdirs():
    part_dirs = [d for d in OUTPUT_DIR.iterdir() if d.is_dir() and d.name.startswith("event_date=")]
    assert len(part_dirs) == 2, (
        f"Expected exactly 2 event_date= subdirectories, found {len(part_dirs)}: "
        f"{[d.name for d in part_dirs]}"
    )


def test_partition_dir_for_date_march_15_exists():
    expected = OUTPUT_DIR / "event_date=2024-03-15"
    assert expected.exists(), "Partition directory for 2024-03-15 must exist"


def test_partition_dir_for_date_march_16_exists():
    expected = OUTPUT_DIR / "event_date=2024-03-16"
    assert expected.exists(), "Partition directory for 2024-03-16 must exist"


def test_no_unexpected_partition_dirs():
    part_dirs = {
        d.name.replace("event_date=", "")
        for d in OUTPUT_DIR.iterdir()
        if d.is_dir() and d.name.startswith("event_date=")
    }
    unexpected = part_dirs - EXPECTED_DATES
    assert not unexpected, f"Unexpected partition directories found: {unexpected}"


# ── Parquet file presence and non-emptiness ───────────────────────────────────

def test_march_15_partition_contains_parquet_file():
    part_dir = OUTPUT_DIR / "event_date=2024-03-15"
    parquet_files = list(part_dir.glob("*.parquet"))
    assert len(parquet_files) >= 1, "2024-03-15 partition must contain at least one .parquet file"


def test_march_16_partition_contains_parquet_file():
    part_dir = OUTPUT_DIR / "event_date=2024-03-16"
    parquet_files = list(part_dir.glob("*.parquet"))
    assert len(parquet_files) >= 1, "2024-03-16 partition must contain at least one .parquet file"


def test_march_15_parquet_file_is_non_empty():
    part_dir = OUTPUT_DIR / "event_date=2024-03-15"
    for pf in part_dir.glob("*.parquet"):
        assert pf.stat().st_size > 0, f"{pf} must be non-empty"


def test_march_16_parquet_file_is_non_empty():
    part_dir = OUTPUT_DIR / "event_date=2024-03-16"
    for pf in part_dir.glob("*.parquet"):
        assert pf.stat().st_size > 0, f"{pf} must be non-empty"


# ── Row counts and data integrity ─────────────────────────────────────────────

def test_total_row_count_matches_input():
    """No records should be silently dropped."""
    with open(EVENTS_FILE) as f:
        total_input = len(json.load(f))

    total_output = 0
    for part_dir in OUTPUT_DIR.iterdir():
        if not part_dir.is_dir():
            continue
        for pf in part_dir.glob("*.parquet"):
            table = read_parquet_file(pf)
            total_output += table.num_rows

    assert total_output == total_input, (
        f"Total rows in Parquet ({total_output}) must equal input events ({total_input}). "
        "Some records were silently dropped."
    )


def test_march_15_partition_has_8_rows():
    part_dir = OUTPUT_DIR / "event_date=2024-03-15"
    total = sum(
        read_parquet_file(pf).num_rows
        for pf in part_dir.glob("*.parquet")
    )
    assert total == 8, f"2024-03-15 partition should have 8 rows, got {total}"


def test_march_16_partition_has_7_rows():
    part_dir = OUTPUT_DIR / "event_date=2024-03-16"
    total = sum(
        read_parquet_file(pf).num_rows
        for pf in part_dir.glob("*.parquet")
    )
    assert total == 7, f"2024-03-16 partition should have 7 rows, got {total}"


# ── Schema correctness ────────────────────────────────────────────────────────

def test_parquet_schema_has_required_columns():
    required_columns = {"timestamp", "event_type", "user_id", "value", "event_date"}
    for part_dir in OUTPUT_DIR.iterdir():
        if not part_dir.is_dir():
            continue
        for pf in part_dir.glob("*.parquet"):
            table = read_parquet_file(pf)
            actual = set(table.schema.names)
            missing = required_columns - actual
            assert not missing, f"{pf} is missing columns: {missing}"


def test_event_date_column_values_match_partition_name():
    """The event_date column value must match the directory partition name."""
    for part_dir in OUTPUT_DIR.iterdir():
        if not part_dir.is_dir() or not part_dir.name.startswith("event_date="):
            continue
        expected_date = part_dir.name.replace("event_date=", "")
        for pf in part_dir.glob("*.parquet"):
            table = read_parquet_file(pf)
            dates_in_file = set(table.column("event_date").to_pylist())
            assert dates_in_file == {expected_date}, (
                f"{pf}: event_date column values {dates_in_file} "
                f"do not match partition name {expected_date}"
            )


# ── Stdout output format ──────────────────────────────────────────────────────
