# Sensitive Data Redaction Pipeline: DOCX Sanitization, PDF Verification, and PPTX Summary

## Problem Statement

You are given two input files:

1. `environment/data/sensitive_template.docx` — A Word document whose XML runs have been deliberately fragmented so that placeholder markers like `{{SSN}}`, `{{FULL_NAME}}`, and `{{ACCOUNT_NO}}` are split across multiple runs. The document also contains a table and a header/footer with additional placeholders.
2. `environment/data/sensitive_report.pdf` — A PDF containing paragraphs of text that include sensitive strings: a full name, a Social Security Number, and an account number embedded in prose.

## Your Tasks

### Task 1 — DOCX Sanitization

Read `environment/data/sensitive_template.docx`. Apply a **two-pass replacement** strategy:

- **Pass 1**: Replace every placeholder marker (`{{SSN}}`, `{{FULL_NAME}}`, `{{ACCOUNT_NO}}`) with its corresponding real sensitive value (provided in `environment/data/sensitive_values.json`).
- **Pass 2**: Replace every real sensitive value with the literal string `[REDACTED]`.

The replacement must handle split-run placeholders correctly — that is, it must work at the paragraph level (assembling the full paragraph text before searching), not at the individual run level. The replacement must cover the main document body, all tables (including nested), and all headers/footers.

Save the sanitized document to `sanitized.docx`.

**Verification**: After saving, re-open `sanitized.docx` and confirm that:
- No paragraph text contains any of the original placeholder markers.
- No paragraph text contains any of the real sensitive values.
- Every location that previously held a placeholder now contains `[REDACTED]`.

### Task 2 — PDF Redaction

Open `environment/data/sensitive_report.pdf` with a PDF library capable of **content-stream redaction** (not visual overlay). For each sensitive string (full name, SSN, account number — same values from `environment/data/sensitive_values.json`):

- Search every page for the string.
- Add a redaction annotation over each match rectangle.
- Apply the redactions so the underlying glyphs are removed from the content stream.

Strip all document metadata from the PDF before saving.

Save the redacted PDF to `redacted.pdf`.

**Verification**: After saving, re-open `redacted.pdf` and extract text from every page. Confirm that none of the sensitive strings appear in the extracted text.

### Task 3 — PowerPoint Summary Report

Using the results from Tasks 1 and 2, create a PowerPoint presentation saved to `redaction_summary.pptx` with **exactly 3 slides**:

- **Slide 1 — Title slide**: Title text must be exactly `"Redaction Pipeline Summary"`. Subtitle text must be exactly `"Automated Sensitive Data Removal Report"`.
- **Slide 2 — DOCX Results slide**: Title must be exactly `"DOCX Sanitization Results"`. The slide body must contain a text frame with at least 2 bullet lines. The first bullet line must contain the text `"Status: CLEAN"` if the DOCX is clean, or `"Status: FAILED"` otherwise. The second bullet line must contain the text `"Redacted occurrences: "` followed by the integer count of `[REDACTED]` markers found in the sanitized DOCX.
- **Slide 3 — PDF Results slide**: Title must be exactly `"PDF Redaction Results"`. The slide body must contain a text frame with at least 2 bullet lines. The first bullet line must contain `"Status: CLEAN"` or `"Status: FAILED"`. The second bullet line must contain `"Pages processed: "` followed by the integer page count of the redacted PDF.

When building the slides, edit text at the **run level** to preserve formatting — do not assign directly to `shape.text` or `text_frame.text`. Construct each bullet line by setting the first run's text and clearing any additional runs in that paragraph.

## Input Files

| File | Description |
|---|---|
| `environment/data/sensitive_template.docx` | DOCX with split-run placeholders |
| `environment/data/sensitive_report.pdf` | PDF containing sensitive strings in prose |
| `environment/data/sensitive_values.json` | JSON mapping `SSN`, `FULL_NAME`, `ACCOUNT_NO` to their real values |

## Output Files

| File | Description |
|---|---|
| `sanitized.docx` | DOCX with all sensitive data replaced by `[REDACTED]` |
| `redacted.pdf` | PDF with sensitive strings removed from content stream and metadata stripped |
| `redaction_summary.pptx` | PowerPoint summary with exactly 3 slides |
| `verification_report.json` | JSON object with keys `docx_clean` (bool), `pdf_clean` (bool), `docx_redacted_count` (int), `pdf_pages` (int) |

## Constraints

- The DOCX replacement **must** work at the paragraph level to handle split runs; run-level-only replacement will fail the tests.
- The PDF redaction **must** be true content-stream redaction; a visual black rectangle drawn on top is not acceptable — the sensitive text must be absent from re-extracted text.
- All three sensitive values must be absent from both output files.
- The `verification_report.json` must reflect the state of the **saved** output files (re-open them to verify, do not rely on in-memory state).
- `docx_redacted_count` must be ≥ 3 (one per placeholder field at minimum).
- The PPTX must have **exactly 3 slides** with the exact titles specified above.
- PPTX text must be built at the run level (first run gets new text, remaining runs cleared).
