# Few-Shot Chain-of-Thought Prompt Template Generator

## Problem Statement

Build a command-line tool that assembles a few-shot chain-of-thought (CoT) prompt template from a set of labeled examples and writes it to disk. The tool must also validate the assembled template against quality constraints and report any violations.

## Input

The tool reads no external input files. All data is defined programmatically within the solution. You must define at least two distinct scenario sets:

1. **Valid scenario**: A task description plus 3 or more labeled examples, each containing:
   - `input`: the question or problem text
   - `reasoning`: a non-empty step-by-step reasoning trace
   - `answer`: the final answer

2. **Invalid scenario**: A set that violates at least one constraint (fewer than 3 examples, or one or more examples with empty reasoning traces).

## Output

The tool writes the following files:

### `prompt_template.json`
A JSON file containing the assembled prompt with these top-level keys:
- `system_prompt`: A string containing the invariant instructions (persona, rules, output format). Must include a format marker string `"FORMAT:"` somewhere in its text.
- `few_shot_examples`: A JSON array of objects, each with keys `input`, `reasoning`, and `answer`.
- `user_template`: A string containing a placeholder `{input}` for the variable part of the prompt.
- `metadata`: An object with at least `example_count` (integer) and `validated` (boolean) fields.

### `prompt_template.txt`
A human-readable text file rendering of the same prompt. It must contain:
- A section header `## System Prompt` followed by the system prompt text.
- For each example, a block with the labels `Q:`, `Reasoning:`, and `Answer:` on separate lines.
- A section header `## User Template` followed by the user template text.
- The string `FORMAT:` somewhere in the file.

### `validation_report.json`
A JSON file with the validation results for both scenarios:
```
{
  "valid_scenario": { "passed": true, "errors": [] },
  "invalid_scenario": { "passed": false, "errors": ["...", ...] }
}
```

## Constraints

- The valid scenario must have **exactly 3** few-shot examples in the assembled template.
- Every example in the valid scenario must have a non-empty `reasoning` field (non-empty means at least 1 character after stripping whitespace).
- The system prompt must contain the exact string `FORMAT:` as a format marker.
- The invalid scenario must fail validation and report at least 1 error message.
- The valid scenario must pass validation (`passed: true`, `errors: []`).
- The `few_shot_examples` array in `prompt_template.json` must be ordered exactly as provided (first example first).
- The `user_template` field must contain the literal placeholder string `{input}`.
