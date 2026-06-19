import json
import os
import pytest


# ── helpers ───────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def manifest():
    """Parse migration_manifest.json."""
    with open("output/migration_manifest.json") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def summary():
    """Parse the persisted validation summary artifact."""
    with open("output/validation_summary.json") as f:
        return json.load(f)


# ── basic execution ───────────────────────────────────────────────────────────

def test_manifest_file_exists():
    assert os.path.isfile("output/migration_manifest.json"), (
        "migration_manifest.json was not created"
    )


def test_validation_summary_is_valid_json(summary):
    assert isinstance(summary, dict)


# ── manifest structure ────────────────────────────────────────────────────────

def test_manifest_is_valid_json():
    with open("output/migration_manifest.json") as f:
        data = json.load(f)  # must not raise
    assert isinstance(data, dict)


def test_manifest_has_orders_key(manifest):
    assert "orders" in manifest, f"'orders' key missing from manifest: {list(manifest)}"


def test_manifest_orders_has_up_key(manifest):
    assert "up" in manifest["orders"], "'up' key missing from manifest['orders']"


def test_manifest_orders_has_down_key(manifest):
    assert "down" in manifest["orders"], "'down' key missing from manifest['orders']"


def test_manifest_up_is_nonempty_string(manifest):
    up = manifest["orders"]["up"]
    assert isinstance(up, str) and len(up.strip()) > 0, (
        f"manifest['orders']['up'] must be a non-empty string, got {up!r}"
    )


def test_manifest_down_is_nonempty_string(manifest):
    down = manifest["orders"]["down"]
    assert isinstance(down, str) and len(down.strip()) > 0, (
        f"manifest['orders']['down'] must be a non-empty string, got {down!r}"
    )


def test_manifest_has_exactly_one_top_level_key(manifest):
    assert list(manifest.keys()) == ["orders"], (
        f"Expected exactly one top-level key 'orders', got {list(manifest.keys())}"
    )


def test_manifest_orders_has_exactly_two_keys(manifest):
    keys = set(manifest["orders"].keys())
    assert keys == {"up", "down"}, (
        f"manifest['orders'] must have exactly 'up' and 'down', got {keys}"
    )


# ── validation summary ────────────────────────────────────────────────────────

def test_summary_has_pre_migration_row_count(summary):
    assert "pre_migration_row_count" in summary


def test_pre_migration_row_count_is_8(summary):
    assert summary["pre_migration_row_count"] == 8, (
        f"Expected pre_migration_row_count=8, got {summary['pre_migration_row_count']}"
    )


def test_post_migration_row_count_is_8(summary):
    assert summary["post_migration_row_count"] == 8, (
        f"Expected post_migration_row_count=8, got {summary['post_migration_row_count']}"
    )


def test_first_name_null_count_is_zero(summary):
    assert summary["first_name_null_count"] == 0, (
        f"Expected first_name_null_count=0, got {summary['first_name_null_count']}"
    )


def test_last_name_null_count_is_zero(summary):
    assert summary["last_name_null_count"] == 0, (
        f"Expected last_name_null_count=0, got {summary['last_name_null_count']}"
    )


def test_rollback_row_count_is_8(summary):
    assert summary["rollback_row_count"] == 8, (
        f"Expected rollback_row_count=8, got {summary['rollback_row_count']}"
    )


def test_rollback_columns_contains_order_id(summary):
    assert "order_id" in summary["rollback_columns"], (
        f"'order_id' not in rollback_columns: {summary['rollback_columns']}"
    )


def test_rollback_columns_contains_customer_name(summary):
    assert "customer_name" in summary["rollback_columns"], (
        f"'customer_name' not in rollback_columns: {summary['rollback_columns']}"
    )


def test_rollback_columns_has_exactly_two_entries(summary):
    cols = summary["rollback_columns"]
    assert len(cols) == 2, (
        f"Expected exactly 2 rollback columns, got {len(cols)}: {cols}"
    )


def test_rollback_columns_no_first_name(summary):
    assert "first_name" not in summary["rollback_columns"], (
        f"'first_name' should not be present after rollback: {summary['rollback_columns']}"
    )


def test_rollback_columns_no_last_name(summary):
    assert "last_name" not in summary["rollback_columns"], (
        f"'last_name' should not be present after rollback: {summary['rollback_columns']}"
    )


# ── up SQL sanity checks ──────────────────────────────────────────────────────

def test_up_sql_references_first_name(manifest):
    up = manifest["orders"]["up"].lower()
    assert "first_name" in up, "'first_name' not found in up SQL"


def test_up_sql_references_last_name(manifest):
    up = manifest["orders"]["up"].lower()
    assert "last_name" in up, "'last_name' not found in up SQL"


def test_down_sql_references_customer_name(manifest):
    down = manifest["orders"]["down"].lower()
    assert "customer_name" in down, "'customer_name' not found in down SQL"


# ── idempotency: running solution twice produces consistent output ─────────────
