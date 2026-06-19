"""Artifact-based tests for the CSV-to-Parquet deduplication pipeline."""

from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

TASK_ROOT = Path(__file__).resolve().parents[1]
INPUT_CSV = TASK_ROOT / "environment/data/sample_events.csv"
OUTPUT_PARQUET = TASK_ROOT / "output/events_deduped.parquet"


def input_df() -> pd.DataFrame:
    return pd.read_csv(
        INPUT_CSV,
        dtype={
            "user_id": "int64",
            "event_ts": "str",
            "event_type": "str",
            "value": "float64",
        },
    )


def output_df() -> pd.DataFrame:
    return pd.read_parquet(OUTPUT_PARQUET)


def expected_df() -> pd.DataFrame:
    return input_df().drop_duplicates(subset=["user_id", "event_ts"], keep="first").reset_index(drop=True)


def test_output_parquet_exists():
    assert OUTPUT_PARQUET.exists()


def test_output_is_valid_parquet():
    meta = pq.read_metadata(OUTPUT_PARQUET)
    assert meta.num_rows >= 0


def test_output_schema_matches_contract():
    table = pq.read_table(OUTPUT_PARQUET)
    assert pa.types.is_integer(table.schema.field("user_id").type)
    assert pa.types.is_string(table.schema.field("event_ts").type)
    assert pa.types.is_string(table.schema.field("event_type").type)
    assert pa.types.is_floating(table.schema.field("value").type)


def test_output_rows_match_first_occurrence_deduplication():
    pd.testing.assert_frame_equal(output_df().reset_index(drop=True), expected_df(), check_dtype=False)


def test_composite_key_is_unique_in_output():
    df = output_df()
    assert not df.duplicated(subset=["user_id", "event_ts"]).any()
