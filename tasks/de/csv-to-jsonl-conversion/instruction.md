# SFT JSONL Dataset Writer for SQL Generation Fine-Tuning

## Problem Statement

You are given a CSV file `environment/data/queries.csv` containing natural-language-to-SQL training examples. Your task is to transform this CSV into two JSONL files (`train.jsonl` and `val.jsonl`) suitable for supervised fine-tuning of a language model.

## Input Format

`environment/data/queries.csv` has the following columns (with a header row):

| Column | Description |
|--------|-------------|
| `id`   | Integer row identifier |
| `question` | Natural language query string |
| `sql`  | Corresponding SQL answer string |
| `split` | Either `train` or `val` |

## Output Format

Produce two files:

- **`train.jsonl`** — one JSON object per line for all rows where `split == "train"`
- **`val.jsonl`** — one JSON object per line for all rows where `split == "val"`

Each line must be a **standalone, self-contained JSON object** with a single top-level key `messages`. The value of `messages` is an array of exactly **three** message objects, in this fixed order:

1. A **system** message that sets the assistant's role (e.g., instructs it to convert natural language to SQL).
2. A **user** message whose content is the `question` field from the CSV row.
3. An **assistant** message whose content is the `sql` field from the CSV row.

Each message object has exactly two keys: `role` and `content`.

### Ordering

Within each output file, rows must be sorted in **ascending order by `id`** for determinism.

### Encoding

Unicode characters must be preserved as-is (not escaped to ASCII sequences).

### Validation

After writing each file, re-read every line and confirm it parses as valid JSON independently.

## Constraints

- No row may appear in both `train.jsonl` and `val.jsonl`.
- Every line in the output files must be valid standalone JSON (parseable in isolation).
- The three messages in each record must appear in the order: system → user → assistant.
- Output files must contain exactly as many lines as there are rows for that split in the CSV.
- The system message content must be identical across all records.
