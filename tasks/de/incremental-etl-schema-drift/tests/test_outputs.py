import json
import pyarrow.parquet as pq
from pathlib import Path


def test_unified_parquet_exists():
    p = Path("output/unified.parquet")
    assert p.exists(), "unified.parquet not found"
    table = pq.read_table(str(p))
    assert table.num_rows > 0, "unified.parquet is empty"


def test_unified_total_rows():
    table = pq.read_table("output/unified.parquet")
    assert table.num_rows == 1000, f"expected 1000 rows, got {table.num_rows}"


def test_discount_pct_is_float():
    """Catches the '15%' string trap — discount_pct must be float, not string."""
    table = pq.read_table("output/unified.parquet")
    col = table.column("discount_pct")
    import pyarrow as pa
    assert pa.types.is_floating(col.type), (
        f"discount_pct should be float, got {col.type}"
    )
    # Values should be fractions (0.0-0.3), not percentages (1-30)
    vals = col.to_pylist()
    assert all(v <= 1.0 for v in vals if v is not None), (
        "discount_pct values should be fractions (<=1.0), not percentages"
    )


def test_user_id_is_integer():
    """All user_id values must be integers (no 'U-' prefix)."""
    table = pq.read_table("output/unified.parquet")
    col = table.column("user_id")
    vals = col.to_pylist()
    for v in vals:
        assert isinstance(v, int), f"user_id should be int, got {type(v).__name__}: {v}"
    assert all(1 <= v <= 1000 for v in vals), "user_id values out of expected range"


def test_etl_summary_schema_changes():
    p = Path("output/etl_summary.json")
    assert p.exists(), "etl_summary.json not found"
    summary = json.load(open(p))
    assert summary["schema_changes_detected"] >= 4, (
        f"expected >=4 schema changes, got {summary['schema_changes_detected']}"
    )
    assert summary["total_rows"] == 1000
    assert summary["n_batches"] == 5
