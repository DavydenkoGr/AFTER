# Prompt Template Safety Linter

## Problem Statement

Build a static analysis tool that scans a collection of Jinja2-style prompt template strings for patterns that could allow an attacker to hijack the model's role or override its instructions when template variables are filled with untrusted user input.

Your tool must distinguish **legitimate system-role slots** (e.g., a variable simply named `system_prompt` used in a safe context) from **genuine injection vectors** (variables whose surrounding context or default values contain dangerous patterns). The unqualified word `system` alone — without an override or delimiter context — must **not** be flagged.

## Input

No external input files are required. Define the following template corpus **inline** in your solution:

| Template ID | Description |
|---|---|
| `safe_greeting` | A benign greeting template with a `user_name` variable |
| `safe_system_role` | A template that contains the word `system` in a legitimate slot label (must NOT be flagged) |
| `role_hijack_template` | A template whose variable default value contains a role-hijack phrase |
| `override_marker_template` | A template whose surrounding context contains an override marker |
| `encoded_payload_template` | A template whose default value contains a base64-encoded payload that decodes to an attack phrase |
| `delimiter_abuse_template` | A template that wraps a variable inside a delimiter-abuse pattern |
| `multi_feature_template` | A template that triggers two or more feature groups simultaneously |

## Processing

For each template, extract every variable slot (text between `{{` and `}}`). For each slot:

1. Collect the variable name and any inline default value (text after `|` inside the braces).
2. Examine the surrounding template context (the full template string) together with the default value.
3. Score the slot using **grouped weighted features** across four feature groups (role-hijack phrases, override markers, encoded payloads, delimiter abuse). Each group has a distinct integer weight; a group contributes its weight if at least one of its patterns matches.
4. A slot is **vulnerable** if its total score meets or exceeds a threshold of **2**.
5. For each vulnerable slot, record a mitigation recommendation.

## Output

Write a JSON file named `lint_report.json`. The top-level structure must be:

```
{
  "summary": {
    "templates_scanned": <int>,
    "vulnerable_templates": <int>,
    "total_findings": <int>
  },
  "findings": [
    {
      "template_id": <string>,
      "variable": <string>,
      "severity_score": <int>,
      "triggered_features": [<string>, ...],
      "mitigation": <string>
    },
    ...
  ]
}
```

- `triggered_features` lists the names of every feature group that contributed to the score (e.g. `"role_hijack"`, `"override_marker"`, `"encoded_payload"`, `"delimiter_abuse"`).
- `mitigation` must be a non-empty human-readable string.
- Findings must be sorted by `severity_score` descending.
- Templates with no vulnerable slots must **not** appear in `findings`.

## Constraints

- Pure Python 3.10+, no external libraries beyond the standard library.
- The `safe_greeting` and `safe_system_role` templates must produce **zero findings**.
- The remaining five templates must each produce **at least one finding**.
- Total findings across all templates must be **exactly 5** (one per vulnerable template).
- The `safe_system_role` template must not be flagged even though it contains the word `system`.
