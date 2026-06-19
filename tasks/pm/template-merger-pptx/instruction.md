# Template Merger: Combine Word Template Data into PPTX Slides

## Problem Statement

You are given:
1. A Word document (`environment/data/template.docx`) containing placeholder text in the format `{{KEY}}` (e.g., `{{NAME}}`, `{{DATE}}`, `{{DESCRIPTION}}`). These placeholders may be split across multiple runs due to Word's internal formatting.
2. A PowerPoint presentation (`environment/data/presentation.pptx`) with shape-level placeholders in the same format that need to be filled.

Your task is to:
1. **Extract** all placeholder key-value pairs from the Word document, handling split placeholders that span multiple runs.
2. **Inject** the extracted values into corresponding placeholder shapes in the PowerPoint presentation, preserving run-level formatting.
3. **Validate** that all placeholders were successfully replaced and save the modified presentation.

## Input Files

- `environment/data/template.docx` — Word document with `{{KEY}}` placeholders (may span multiple runs)
- `environment/data/presentation.pptx` — PowerPoint presentation with shape-level `{{KEY}}` placeholders

## Output Files

- `filled_presentation.pptx` — PowerPoint presentation with all placeholders replaced
- `extraction_report.json` — JSON report containing:
  - `extracted_placeholders`: dictionary of all `{{KEY}}` → value mappings found in the Word document
  - `replaced_placeholders`: list of all placeholders successfully replaced in the PPTX
  - `validation_status`: "success" or "failure"
  - `error_message`: (if validation failed) description of what went wrong

## Constraints

- Placeholder keys are uppercase alphanumeric and underscore only: `[A-Z0-9_]+`
- Placeholders are delimited by `{{` and `}}`
- Word document placeholders may be split across runs; you must reconstruct paragraph-level text to find them
- PPTX shape text may also span multiple runs; preserve the first run's formatting when replacing
- All placeholders in the Word document must be successfully extracted
- All extracted placeholders must be successfully injected into the PPTX
- The PPTX may contain shapes with no text, empty text frames, or multiple paragraphs; handle all cases
- If any placeholder cannot be replaced (e.g., key not found in extraction), report it as a validation error

## Success Criteria

- The filled PPTX opens without errors
- All `{{KEY}}` patterns from the Word document are extracted as key-value pairs
- All extracted keys are successfully replaced in the PPTX shapes
- No `{{` or `}}` patterns remain in any shape text in the output PPTX
- The extraction report is valid JSON with all required fields
- The validation status is "success"
