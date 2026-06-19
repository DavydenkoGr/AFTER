# Synthetic Receipt PDF Corpus Generator

## Problem Statement

Build a pipeline that generates a batch of PDF receipts from structured records, extracts the text back out of each PDF, verifies round-trip fidelity, and serializes the verified corpus to a JSONL file.

## Input

No external input files are required. The program defines **exactly 5** synthetic receipt records internally. Each record must contain:

- `vendor`: string (store/business name)
- `date`: string in `YYYY-MM-DD` format
- `items`: list of `{"name": str, "qty": int, "unit_price": float}` dicts (at least 2 items per receipt)
- `tax_rate`: float (e.g. `0.08` for 8%)

The subtotal, tax amount, and total must be computed from the items and tax rate.

## Processing Steps

1. For each receipt record, render it as a PDF file named `receipt_<N>.pdf` (where N is 1-indexed: `receipt_1.pdf` … `receipt_5.pdf`). Each PDF must contain:
   - The vendor name
   - The date
   - A line-item table (item name, quantity, unit price, line total)
   - Subtotal, tax, and total lines

2. Re-open each generated PDF using a layout-aware text extraction library and extract all text from every page.

3. Assert (raising an exception if any check fails) that the extracted text contains:
   - The vendor name
   - The date string
   - The formatted total amount (e.g. `"$12.34"` or `"12.34"` — your choice of format, but it must be consistent between what you write into the PDF and what you check for)

4. Build a list of verified receipt dicts. Each dict must have these exact keys:
   - `vendor` — the vendor name string
   - `date` — the date string
   - `items` — the list of item dicts (each with `name`, `qty`, `unit_price`)
   - `subtotal` — float rounded to 2 decimal places
   - `tax` — float rounded to 2 decimal places
   - `total` — float rounded to 2 decimal places
   - `extracted_text` — the full text string extracted from the PDF
   - `pdf_file` — the filename of the generated PDF (e.g. `"receipt_1.pdf"`)

5. Write all 5 verified receipt dicts as newline-delimited JSON to `receipts_corpus.jsonl` (one JSON object per line, no trailing newline after the last record).

## Output Files

| File | Description |
|---|---|
| `receipt_1.pdf` … `receipt_5.pdf` | Generated PDF receipts |
| `receipts_corpus.jsonl` | JSONL corpus with extracted text and structured fields |

## Constraints

- Exactly 5 PDF files must be produced.
- The JSONL file must contain exactly 5 lines.
- Each PDF must be a valid, parser-readable PDF (text must be selectable/extractable, not just visually rendered).
- All monetary values in the JSONL must be floats rounded to 2 decimal places.
- The `extracted_text` field must be non-empty for every record.
- The program must exit with code 0 on success and raise/exit with a non-zero code if any round-trip assertion fails.
