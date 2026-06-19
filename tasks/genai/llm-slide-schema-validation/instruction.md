# LLM Output Schema Slide Validator

## Problem Statement

You are given a PowerPoint file `environment/data/llm_output_deck.pptx` produced by an LLM-driven pipeline. Each slide is expected to contain exactly three labeled fields in its text content:

- `Summary:`
- `Confidence:`
- `Sources:`

Your task is to validate every slide in the deck and produce a JSON report describing which slides conform to the schema and which do not.

## Input

- **File**: `environment/data/llm_output_deck.pptx` — a PowerPoint deck with 4 slides. Some slides have all required fields, some are missing one or more fields, and at least one slide has a field label that is split across multiple text runs within a single paragraph (so naive text extraction may miss it).

## Output

Write a file named `validation_report.json`. The file must contain a JSON array with one object per slide, in slide order (0-indexed). Each object must have the following keys:

- `slide_index` (integer): 0-based index of the slide.
- `status` (string): `"ok"` if all three required fields are present, `"fail"` otherwise.
- `missing_fields` (array of strings): the list of required field labels that were not found on this slide. Empty array if status is `"ok"`.

### Example Output Shape

```json
[
  {"slide_index": 0, "status": "ok", "missing_fields": []},
  {"slide_index": 1, "status": "fail", "missing_fields": ["Confidence:"]},
  {"slide_index": 2, "status": "fail", "missing_fields": ["Summary:", "Sources:"]},
  {"slide_index": 3, "status": "ok", "missing_fields": []}
]
```

## Constraints

- You must detect field labels even when a label like `Summary:` is split across multiple runs within the same paragraph (e.g., one run contains `"Sum"` and the next contains `"mary:"`). Concatenate all runs within each paragraph to form the full paragraph text before checking for labels.
- You must validate your findings by reopening the saved output file and re-reading it to confirm the report is correct before finishing.
- The required fields are exactly: `Summary:`, `Confidence:`, `Sources:` (case-sensitive, colon included).
- The report array must contain exactly 4 entries, one per slide.
- Do not rely on slide titles or placeholder indices — inspect all shapes with text content on each slide.
