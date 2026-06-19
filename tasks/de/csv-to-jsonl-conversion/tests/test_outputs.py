import csv
import json
from pathlib import Path

import pytest


def read_jsonl(path):
    lines = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line:
                lines.append(json.loads(line))
    return lines


def read_csv_splits():
    train_ids, val_ids = [], []
    with open("environment/data/queries.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["split"] == "train":
                train_ids.append(int(row["id"]))
            else:
                val_ids.append(int(row["id"]))
    return sorted(train_ids), sorted(val_ids)


# --- File existence ---

def test_train_jsonl_exists():
    assert Path("output/train.jsonl").exists(), "train.jsonl was not created"


def test_val_jsonl_exists():
    assert Path("output/val.jsonl").exists(), "val.jsonl was not created"


# --- Line counts match CSV splits ---

def test_train_line_count_matches_csv():
    train_ids, _ = read_csv_splits()
    records = read_jsonl("output/train.jsonl")
    assert len(records) == len(train_ids), (
        f"Expected {len(train_ids)} train lines, got {len(records)}"
    )


def test_val_line_count_matches_csv():
    _, val_ids = read_csv_splits()
    records = read_jsonl("output/val.jsonl")
    assert len(records) == len(val_ids), (
        f"Expected {len(val_ids)} val lines, got {len(records)}"
    )


# --- Every line is valid standalone JSON ---

def test_every_train_line_is_valid_json():
    with open("output/train.jsonl", "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            line = line.rstrip("\n")
            if not line:
                continue
            try:
                json.loads(line)
            except json.JSONDecodeError as e:
                pytest.fail(f"train.jsonl line {i} is not valid JSON: {e}")


def test_every_val_line_is_valid_json():
    with open("output/val.jsonl", "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            line = line.rstrip("\n")
            if not line:
                continue
            try:
                json.loads(line)
            except json.JSONDecodeError as e:
                pytest.fail(f"val.jsonl line {i} is not valid JSON: {e}")


# --- Top-level structure ---

def test_train_records_have_messages_key():
    records = read_jsonl("output/train.jsonl")
    for i, rec in enumerate(records):
        assert "messages" in rec, f"train.jsonl line {i} missing 'messages' key"


def test_val_records_have_messages_key():
    records = read_jsonl("output/val.jsonl")
    for i, rec in enumerate(records):
        assert "messages" in rec, f"val.jsonl line {i} missing 'messages' key"


# --- Message count per record ---

def test_train_records_have_three_messages():
    records = read_jsonl("output/train.jsonl")
    for i, rec in enumerate(records):
        assert len(rec["messages"]) == 3, (
            f"train.jsonl line {i} has {len(rec['messages'])} messages, expected 3"
        )


def test_val_records_have_three_messages():
    records = read_jsonl("output/val.jsonl")
    for i, rec in enumerate(records):
        assert len(rec["messages"]) == 3, (
            f"val.jsonl line {i} has {len(rec['messages'])} messages, expected 3"
        )


# --- Role ordering: system -> user -> assistant ---

def test_train_role_order():
    records = read_jsonl("output/train.jsonl")
    expected_roles = ["system", "user", "assistant"]
    for i, rec in enumerate(records):
        actual_roles = [m["role"] for m in rec["messages"]]
        assert actual_roles == expected_roles, (
            f"train.jsonl line {i} has role order {actual_roles}, expected {expected_roles}"
        )


def test_val_role_order():
    records = read_jsonl("output/val.jsonl")
    expected_roles = ["system", "user", "assistant"]
    for i, rec in enumerate(records):
        actual_roles = [m["role"] for m in rec["messages"]]
        assert actual_roles == expected_roles, (
            f"val.jsonl line {i} has role order {actual_roles}, expected {expected_roles}"
        )


# --- No cross-contamination between splits ---

def test_no_cross_contamination():
    train_ids, val_ids = read_csv_splits()
    train_set = set(train_ids)
    val_set = set(val_ids)
    assert train_set.isdisjoint(val_set), (
        f"IDs appear in both splits: {train_set & val_set}"
    )


def test_train_content_not_in_val():
    """User content in train.jsonl should not appear in val.jsonl (no cross-contamination)."""
    train_records = read_jsonl("output/train.jsonl")
    val_records = read_jsonl("output/val.jsonl")
    train_questions = {rec["messages"][1]["content"] for rec in train_records}
    val_questions = {rec["messages"][1]["content"] for rec in val_records}
    overlap = train_questions & val_questions
    assert len(overlap) == 0, f"Questions appear in both splits: {overlap}"


# --- Deterministic ordering by id ---

def test_train_sorted_by_id():
    train_ids, _ = read_csv_splits()
    records = read_jsonl("output/train.jsonl")
    # Extract user content and match back to CSV to verify ordering
    with open("environment/data/queries.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        csv_rows = {int(r["id"]): r for r in reader}
    train_csv_sorted = sorted(
        [r for r in csv_rows.values() if r["split"] == "train"],
        key=lambda r: int(r["id"])
    )
    for i, (rec, csv_row) in enumerate(zip(records, train_csv_sorted)):
        assert rec["messages"][1]["content"] == csv_row["question"], (
            f"train.jsonl line {i} is out of order by id"
        )


def test_val_sorted_by_id():
    _, val_ids = read_csv_splits()
    records = read_jsonl("output/val.jsonl")
    with open("environment/data/queries.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        csv_rows = {int(r["id"]): r for r in reader}
    val_csv_sorted = sorted(
        [r for r in csv_rows.values() if r["split"] == "val"],
        key=lambda r: int(r["id"])
    )
    for i, (rec, csv_row) in enumerate(zip(records, val_csv_sorted)):
        assert rec["messages"][1]["content"] == csv_row["question"], (
            f"val.jsonl line {i} is out of order by id"
        )


# --- Content correctness ---

def test_train_user_content_matches_csv():
    with open("environment/data/queries.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        csv_train = sorted(
            [r for r in reader if r["split"] == "train"],
            key=lambda r: int(r["id"])
        )
    records = read_jsonl("output/train.jsonl")
    for i, (rec, row) in enumerate(zip(records, csv_train)):
        assert rec["messages"][1]["content"] == row["question"], (
            f"train.jsonl line {i} user content mismatch"
        )


def test_train_assistant_content_matches_csv():
    with open("environment/data/queries.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        csv_train = sorted(
            [r for r in reader if r["split"] == "train"],
            key=lambda r: int(r["id"])
        )
    records = read_jsonl("output/train.jsonl")
    for i, (rec, row) in enumerate(zip(records, csv_train)):
        assert rec["messages"][2]["content"] == row["sql"], (
            f"train.jsonl line {i} assistant content mismatch"
        )


# --- System message consistency ---

def test_system_message_consistent_across_train():
    records = read_jsonl("output/train.jsonl")
    system_contents = {rec["messages"][0]["content"] for rec in records}
    assert len(system_contents) == 1, (
        f"System message is not consistent across train records: {system_contents}"
    )


def test_system_message_consistent_across_val():
    records = read_jsonl("output/val.jsonl")
    system_contents = {rec["messages"][0]["content"] for rec in records}
    assert len(system_contents) == 1, (
        f"System message is not consistent across val records: {system_contents}"
    )


def test_system_message_same_in_both_splits():
    train_records = read_jsonl("output/train.jsonl")
    val_records = read_jsonl("output/val.jsonl")
    train_sys = train_records[0]["messages"][0]["content"]
    val_sys = val_records[0]["messages"][0]["content"]
    assert train_sys == val_sys, (
        f"System message differs between splits: train={train_sys!r}, val={val_sys!r}"
    )


# --- Message objects have role and content keys only ---

def test_message_objects_have_role_and_content():
    for path in ["output/train.jsonl", "output/val.jsonl"]:
        records = read_jsonl(path)
        for i, rec in enumerate(records):
            for j, msg in enumerate(rec["messages"]):
                assert "role" in msg, f"{path} line {i} message {j} missing 'role'"
                assert "content" in msg, f"{path} line {i} message {j} missing 'content'"
