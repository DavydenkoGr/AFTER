import csv
import json

SYSTEM_MESSAGE = "You are an expert SQL assistant. Convert the user's natural language question into a valid SQL query."

def load_csv(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({
                "id": int(row["id"]),
                "question": row["question"],
                "sql": row["sql"],
                "split": row["split"],
            })
    return rows

def make_record(row):
    return {
        "messages": [
            {"role": "system", "content": SYSTEM_MESSAGE},
            {"role": "user", "content": row["question"]},
            {"role": "assistant", "content": row["sql"]},
        ]
    }

def write_jsonl(path, records):
    with open(path, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

def validate_jsonl(path):
    with open(path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            line = line.rstrip("\n")
            if not line:
                continue
            parsed = json.loads(line)  # raises if invalid
            assert "messages" in parsed, f"Line {i} missing 'messages' key"
            assert isinstance(parsed["messages"], list), f"Line {i} 'messages' is not a list"

def main():
    rows = load_csv("../environment/data/queries.csv")

    train_rows = sorted([r for r in rows if r["split"] == "train"], key=lambda r: r["id"])
    val_rows = sorted([r for r in rows if r["split"] == "val"], key=lambda r: r["id"])

    train_records = [make_record(r) for r in train_rows]
    val_records = [make_record(r) for r in val_rows]

    write_jsonl("train.jsonl", train_records)
    write_jsonl("val.jsonl", val_records)

    validate_jsonl("train.jsonl")
    validate_jsonl("val.jsonl")

    print(f"Wrote {len(train_records)} lines to train.jsonl")
    print(f"Wrote {len(val_records)} lines to val.jsonl")

if __name__ == "__main__":
    main()
