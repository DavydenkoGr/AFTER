# Redact Sensitive Data in PDF and Update Presentation References

## Problem Statement

You are given two files:
1. A PDF document (`environment/data/sensitive.pdf`) containing sensitive text such as names, email addresses, and identifiers embedded in the content stream.
2. A PowerPoint presentation (`environment/data/presentation.pptx`) that quotes or references the same sensitive strings across slides and speaker notes.

Your task is to:
1. **Redact sensitive data from the PDF** by identifying and removing the underlying glyphs from the content stream (not just overlaying a black box).
2. **Update matching text in the presentation** by replacing all occurrences of the sensitive strings with a placeholder value (`[REDACTED]`), while preserving paragraph and run-level formatting.
3. **Validate the redaction** by confirming that the sensitive strings are no longer extractable from either file.

## Input Files

- `environment/data/sensitive.pdf` — A PDF with embedded sensitive text (names, emails, identifiers).
- `environment/data/presentation.pptx` — A PowerPoint presentation that references the same sensitive strings in slide text and speaker notes.

## Output Files

- `redacted.pdf` — The PDF with sensitive text removed from the content stream.
- `updated.pptx` — The presentation with sensitive strings replaced by `[REDACTED]`.
- `redaction_report.json` — A JSON report documenting:
  - `sensitive_strings` (list): The strings that were redacted.
  - `pdf_redactions` (dict): Mapping of each sensitive string to the number of occurrences redacted in the PDF.
  - `pptx_replacements` (dict): Mapping of each sensitive string to the number of occurrences replaced in the presentation.
  - `validation` (dict): Results of post-redaction validation, confirming sensitive strings are absent from both files.

## Constraints

- Redaction must use true content-stream removal (not visual overlay).
- All occurrences of sensitive strings must be replaced in the presentation, across all slides and speaker notes.
- Paragraph and run-level formatting in the presentation must be preserved where possible.
- The redaction report must be valid JSON.
- Both output files must be readable and valid after processing.

## Validation

After redaction and replacement:
- Re-extract text from the redacted PDF and confirm no sensitive strings remain.
- Re-extract text from the updated presentation and confirm no sensitive strings remain.
- The report must accurately count redactions and replacements.
