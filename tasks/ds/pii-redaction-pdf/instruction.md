# Redact PII from a Data Science Project Report PDF

## Problem Statement

You are given a draft analysis report PDF (`environment/data/draft_report.pdf`) that contains sensitive personally identifiable information (PII) including analyst names, email addresses, and an internal project code. Before this report can be shared externally, all PII must be permanently removed — not merely hidden visually — from the document, and the document's metadata must also be cleared.

## What You Must Do

1. Open `environment/data/draft_report.pdf`.
2. Identify and permanently remove the following PII strings from every page:
   - `Dr. Eleanor Voss`
   - `Marcus Thibodeau`
   - `Priya Nandakumar`
   - `evoss@dataintel.internal`
   - `m.thibodeau@dataintel.internal`
   - `p.nandakumar@dataintel.internal`
   - `PROJECT-X7749-ALPHA`
3. The removal must be a true content-stream redaction (underlying text glyphs eliminated), not a visual overlay. Redacted areas should be filled with solid black.
4. Strip all document metadata (author, title, subject, creator, producer, keywords, etc.).
5. Save the result as `redacted_report.pdf`, using maximum garbage collection.
6. Verify correctness by reopening `redacted_report.pdf` and confirming that none of the PII strings appear in the extracted text of any page.

## Input

- `environment/data/draft_report.pdf` — a multi-page PDF containing the draft report with embedded PII.

## Output

- `redacted_report.pdf` — the redacted PDF with all PII permanently removed and metadata cleared.

## Constraints

- The output file must be a valid PDF that can be reopened and parsed.
- None of the seven PII strings listed above may appear anywhere in the text extractable from `redacted_report.pdf`.
- The document metadata in `redacted_report.pdf` must be empty (no author, title, subject, creator, producer, or keywords fields populated).
- The redacted PDF must retain the same number of pages as the original.
- Non-PII content must remain present in the document (the report body text should not be entirely blank).
