# Conditional Section Removal in Word Documents

## Problem Statement

You must implement a function `apply_conditional_sections(doc_path, flags, output_path)` that processes a Word document containing conditional block markers of the form `{{IF_FEATURENAME}}` and `{{END_IF_FEATURENAME}}`. Each such block spans one or more paragraphs.

## Behavior

For each conditional block identified by a feature name:

- If the corresponding flag is **True**: keep the content paragraphs between the markers, but **remove** the marker paragraphs themselves (the paragraph containing `{{IF_FEATURENAME}}` and the paragraph containing `{{END_IF_FEATURENAME}}` are deleted entirely).
- If the corresponding flag is **False**: remove **all** paragraphs in the block, including the marker paragraphs and every content paragraph between them.

Marker paragraphs contain exactly the marker text and nothing else meaningful. Each marker appears on its own paragraph.

## Input

- `doc_path` (str): path to the input `.docx` file
- `flags` (dict): mapping from feature name strings (e.g. `"FEATUREX"`) to booleans
- `output_path` (str): path where the processed `.docx` should be saved

## Output

A `.docx` file saved at `output_path` with the conditional blocks processed according to the flags.

## Constraints

- A document may contain multiple independent conditional blocks, each with a distinct feature name.
- Conditional blocks do **not** nest inside each other.
- Each marker (`{{IF_...}}` or `{{END_IF_...}}`) appears alone in its own paragraph.
- The marker text may be split across multiple XML runs within the paragraph; your implementation must handle this correctly by reading the full paragraph text rather than individual runs.
- Paragraphs outside any conditional block must remain unchanged.
- You must remove paragraphs at the XML level — setting paragraph text to empty string is not sufficient, as the paragraph element itself must be deleted from the document body.
- The solution must be implemented as a standalone script `solution.py` that, when run, calls `apply_conditional_sections` with several test cases and writes output files with the specified filenames.

## Script Contract

When `solution.py` is executed directly, it must:

1. Load the provided `environment/data/template.docx` input file.
2. Produce `output_true.docx` — processed with `{"FEATUREX": True, "FEATUREY": False, "FEATUREZ": True}`.
3. Produce `output_false.docx` — processed with `{"FEATUREX": False, "FEATUREY": True, "FEATUREZ": False}`.
4. Produce `output_all_true.docx` — processed with all flags True.
5. Produce `output_all_false.docx` — processed with all flags False.

The `environment/data/template.docx` input file is provided before `solution.py` runs.
