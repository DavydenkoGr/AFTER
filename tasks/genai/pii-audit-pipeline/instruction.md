# Synthetic QA Dataset PII Audit

## Problem Statement

You are given a batch of synthetic question-answer (QA) pairs that are candidates for a fine-tuning dataset. Some records contain personally identifiable information (PII) that must be detected, reported, and masked before the dataset can be used.

Your task is to build an auditing pipeline that:
1. Processes each QA record (both the `question` and `answer` fields)
2. Detects any PII present in either field
3. Produces a **cleaned JSONL dataset** with PII masked
4. Produces a **JSON audit report** listing which records were flagged, what PII types were found, and how many instances of each type appeared

## Input

The QA records are defined **inline** in your solution — no external input files are required. Define at least 12 QA records with deliberate PII injections covering all supported PII types across both `question` and `answer` fields. Some records should be clean (no PII). Each record must have:
- `id`: a unique string identifier (e.g. `"qa_001"`)
- `question`: a string
- `answer`: a string

## Output Files

### `cleaned_dataset.jsonl`
One JSON object per line. Each line must have:
- `id`: the original record ID
- `question`: the question text with all PII replaced by label tokens
- `answer`: the answer text with all PII replaced by label tokens

### `audit_report.json`
A JSON object with the following top-level keys:
- `total_records`: integer — total number of QA records processed
- `flagged_record_ids`: list of record IDs that contained at least one PII instance
- `pii_summary`: a dict mapping each PII type label token (e.g. `"[SSN]"`) to the **total instance count** across all records and both fields
- `record_details`: a list of objects, one per flagged record, each containing:
  - `id`: the record ID
  - `pii_instances`: a list of objects, each with `field` (`"question"` or `"answer"`), `type` (the label token), and `span` (the original matched text)

## Constraints

- PII detection must use **ordered pattern matching**: more specific patterns must be applied before broader ones that could subsume them. In particular, SSN-shaped strings must be labeled as SSN, not as phone numbers.
- Supported PII types and their label tokens must follow the standard set: SSN, credit card numbers, email addresses, and phone numbers — in that application order.
- Instance counts in the audit report are **per instance** (each individual match), not per record.
- Records with no PII must still appear in `cleaned_dataset.jsonl` but must **not** appear in `flagged_record_ids` or `record_details`.
- The `pii_summary` must only include types that were actually found (no zero-count entries).
- All output must be valid JSON/JSONL.
