# Eval Harness: Golden-Set Answer Extraction from a PDF Q&A Document

## Problem Statement

You are building the data-preparation stage of an LLM evaluation harness. A benchmark document has been provided as a PDF file named `environment/data/qa_benchmark.pdf`. The document contains a two-column table of question-answer pairs that spans multiple pages. The header row (`Question`, `Answer`) is repeated at the top of every page.

Your task is to:
1. Extract all Q&A rows from every page of the PDF.
2. Remove duplicate header rows that appear at the top of each page after the first.
3. Strip any blank or footnote rows (rows where either the question or answer cell is empty or whitespace-only).
4. Produce a list of records, each containing three fields: `question` (string), `answer` (string), and `page` (integer, 1-based page number where the row was found).
5. Serialize the list as a JSON array to a file named `golden_set.json`.

## Input

- `environment/data/qa_benchmark.pdf` — a multi-page PDF containing a two-column Q&A table with repeated headers per page.

## Output

- `golden_set.json` — a JSON file containing a JSON array of objects. Each object has exactly the keys `question`, `answer`, and `page`. Values for `question` and `answer` are non-empty strings with leading/trailing whitespace stripped. Value for `page` is an integer.

## Constraints

- The PDF contains exactly **30 Q&A pairs** spread across multiple pages.
- The output JSON array must contain exactly **30 records**.
- No record may have an empty or whitespace-only `question` or `answer`.
- No record may be a duplicate of the header row (i.e., `question` must not equal `"Question"` and `answer` must not equal `"Answer"`).
- Records must appear in the same order as they appear in the document (top-to-bottom, page-by-page).
- All string values must be stripped of leading and trailing whitespace.
