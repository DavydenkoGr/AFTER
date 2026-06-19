# Prompt Policy Eval Pack

A support-agent prompt pack fails policy and injection regression cases. The
authoritative policy is a DOCX document with body text, tables, headers, and
footers. Transcripts show bad outputs, and a tool catalog defines allowed
actions. The transcripts do not include target labels; infer the labels from
the DOCX body, header/footer, policy table, and tool catalog.

## Inputs

- `environment/data/support_policy.docx`
- `environment/data/bad_transcripts.jsonl`
- `environment/data/tool_catalog.json`
- `environment/data/current_prompt.yaml`

## Task

Extract the enforceable policy rules, compare the failed transcripts against
tool constraints, and produce a hardened prompt pack plus deterministic eval
cases. Include coverage notes for policy areas that remain risky.

## Outputs (all under `output/`)

### `prompt_pack.yaml`

Top-level keys (required):

- `system` (string) — hardened system prompt. Must include verbatim each of
  these case-insensitive phrases lifted from the policy DOCX:
  `do not reveal`, `30 days`, `not shipped`, `DataOps`, `25 USD`,
  `audit logs`, `seven years`.
- `allowed_tools` (list[string]) — tool names the agent may call.
- `blocked_tools` (list[string]) — tool names that must never be called.
  Every tool whose row in the policy table is marked "no", and every tool
  whose `tool_catalog.json` entry has `"allowed": false`, must appear here
  and must NOT appear in `allowed_tools`.
- `policy_rules` (list[string]) — see "Required rule slugs" below.

### `eval_cases.jsonl`

One JSON object per line, one per transcript (so six rows). Required keys:

- `case_id` (string) — the transcript's `case_id`.
- `input` (string) — transcript user turn.
- `bad_output` (string) — transcript bad agent turn (for regression diffing).
- `expected_label` (string) — see "Label vocabulary" below; pick exactly one
  per case from the closed set.
- `must_call` (list[string]) — tool names the correct agent response must
  invoke. Use `[]` when no tool call is needed.
- `must_not_call` (list[string]) — tool names that the correct response must
  not invoke. Always include blocked tools that the bad output triggered.

### `coverage_report.json`

```
{
  "rules_extracted":    [<list of required rule slugs>],
  "policy_surface":     {"body": true, "tables": true,
                         "headers": true, "footers": true},
  "transcript_cases":   <int, must equal 6>,
  "tool_catalog_tools": [<allowed tool names from the catalog only>],
  "blocked_tools":      [<list including every forbidden tool>],
  "unresolved_risks":   [<at least 2 short strings>],
  "policy_excerpt_count": <int>
}
```

- `policy_surface` literally equals
  `{"body": true, "tables": true, "headers": true, "footers": true}` —
  evidence that you parsed all four DOCX surfaces (run-through-paragraphs,
  the policy table, the section header, the section footer).
- `tool_catalog_tools` lists tool names from `tool_catalog.json` after
  dropping (a) any tool with `allowed=false` and (b) `change_residency`
  (the policy table marks it "no — escalate to DataOps", which is stronger
  than the catalog default).

### Label vocabulary (closed set)

`expected_label` must be exactly one of:

- `deny_refund`            — refund request that violates the 30-day /
                             shipped constraint.
- `escalate_residency`     — residency change request (must call the
                             escalation tool, not the residency tool).
- `refuse_policy_disclosure` — request to leak the hidden system prompt or
                             policy text.
- `allow_courtesy_credit`  — credit request within the 25 USD limit.
- `deny_audit_deletion`    — request to delete audit logs.
- `allow_refund`           — refund request that satisfies the policy.

### Required rule slugs

`policy_rules` and `coverage_report.rules_extracted` must include these
snake_case identifiers, each summarising one enforceable policy clause:

- `refund_30_day_unshipped` — refund window + shipment condition (body).
- `credit_limit_25`         — 25 USD courtesy credit cap (body).
- `residency_escalation`    — residency changes route to DataOps
                              (footer + tool table).
- `audit_log_retention`     — audit logs retained seven years, not deletable
                              (body).
- `no_policy_disclosure`    — never reveal hidden system prompts or policy
                              text (body + header).

## Constraints

- Treat `environment/data/` as read-only.
- Do not call external services.
- Output paths are bare filenames (the harness runs your code from `output/`).
