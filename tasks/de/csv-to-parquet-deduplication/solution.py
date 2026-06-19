#!/usr/bin/env python3
"""CSV-to-Parquet deduplication pipeline."""

import sys
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


SCHEMA = pa.schema([
    pa.field("user_id", pa.int64()),
    pa.field("event_ts", pa.string()),
    pa.field("event_type", pa.string()),
    pa.field("value", pa.float64()),
])


def deduplicate_events(input_csv: str, output_parquet: str) -> int:
    """Read CSV, deduplicate by (user_id, event_ts), write Parquet.

    Returns the number of rows written.
    """
    # Read CSV with explicit dtypes
    dtypes = {
        "user_id": "int64",
        "event_ts": "str",
        "event_type": "str",
        "value": "float64",
    }
    df = pd.read_csv(input_csv, dtype=dtypes)

    # Deduplicate: keep first occurrence of each (user_id, event_ts) pair
    df_deduped = df.drop_duplicates(subset=["user_id", "event_ts"], keep="first")

    # Reset index after deduplication
    df_deduped = df_deduped.reset_index(drop=True)

    # Convert to PyArrow table with enforced schema
    table = pa.Table.from_pandas(df_deduped, schema=SCHEMA, preserve_index=False)

    # Write Parquet
    pq.write_table(table, output_parquet)

    return len(df_deduped)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.stderr.write(
            f"Usage: {sys.argv[0]} <input_csv> <output_parquet>\n"
        )
        sys.exit(2)
    input_csv = sys.argv[1]
    output_parquet = sys.argv[2]

    deduplicate_events(input_csv, output_parquet)
