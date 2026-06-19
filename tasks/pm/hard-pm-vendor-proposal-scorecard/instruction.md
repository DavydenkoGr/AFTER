# Vendor Proposal Scorecard

You are evaluating three vendor proposals for an internal procurement review.
The proposal documents, pricing workbook, rubric, and requirements are all
local task inputs.

## Inputs

- `environment/data/proposals/alpha.docx`, `beta.docx`, `gamma.docx` — one
  per vendor. Each proposal contains lines starting with `Commitment:`,
  `Exception:`, or `Support:`.
- `environment/data/pricing.xlsx` — two sheets:
  - `Pricing`: columns `Vendor, Annual License, Implementation, Discount`.
  - `Assumptions`: columns `Vendor, Travel, IntegrationRisk`. The
    `Assumptions` sheet is visible and must be read.
- `environment/data/rubric.json` — weights, disqualifiers, tie-breakers,
  scoring rules, and the recommendation phrase template (see "Scoring
  contract" below).
- `environment/data/requirements.md` — hard requirements and preferred items.
- `environment/data/clarifications.jsonl` — one JSON object per line, fields
  `vendor`, `topic`, `finding`.

## Task

Inspect each vendor's commitments and exceptions, reconcile the pricing
workbook (including the `Assumptions` sheet), incorporate the
clarifications, apply the weighted rubric, and choose the recommended
vendor. Disqualifying exceptions zero a vendor's total even when the price
is attractive.

## Scoring contract (mirrors `rubric.json` → `scoring`)

The four component scores are integers/floats in `[0, 100]`. Apply them
exactly as written; matching is case-insensitive against the proposal text.

### Technical (base 45, cap 100)
- `+25` if the proposal contains "EU and US data residency".
- `+15` if the proposal contains "audit log export is included".
- `+12` if the proposal contains "99.95"; otherwise `+7` if it contains "99.90".

### Delivery (base 50, cap 100)
- Parse `N` from "implementation in N weeks". Add
  `max(0, 14 - N) * 5`.
- `+15` if "named success manager" appears AND "no named" does not.
- `+10` if "24x5" appears.

### Price
- `total_cost = (license + implementation + travel + clarification_cost) * (1 - discount)`.
  `license`, `implementation`, `discount` come from the `Pricing` sheet;
  `travel` from the `Assumptions` sheet; `clarification_cost` per the rule
  below (default `0`).
- `price = clamp(0, 100, 120 - (total_cost - 130000) / 1200)`.

### Risk (base 100, floor 0, cap 100)
- Subtract `4 * IntegrationRisk` (from `Assumptions`).
- If the proposal contains "cannot support EU residency" (case-insensitive)
  → set `risk = 0`.
- If the proposal contains "requires a custom paid integration" → subtract
  `25`.

### Clarification rules
- For each clarification row whose `finding` contains a bare integer
  `>= 1000` (a USD amount), use the first such integer as that vendor's
  `clarification_cost`. Other clarifications contribute `0`.
- Append each clarification finding to the vendor's evidence list as
  `Clarification: <finding>`.

### Disqualifiers
- If a proposal contains any substring in `rubric.disqualifiers`, the
  vendor is disqualified: `total = 0` and the vendor appears in
  `disqualified_vendors`.

### Aggregation
- `total = round(technical*0.30 + delivery*0.20 + price*0.25 + risk*0.25, 1)`.
- Round component scores to 1 decimal; `total_cost` to 2 decimals.
- Rank by `(-total, -risk, -delivery, -price, vendor)` ascending so the
  best vendor is first (ties broken per `rubric.tie_breaker`).

## Outputs (write into `output/` using bare filenames)

### `decision_trace.json`
```json
{
  "recommended_vendor": "<vendor>",
  "ranked_vendors": ["<best>", "<second>", "<third>"],
  "component_scores": {
    "<vendor>": {"technical": <num>, "delivery": <num>, "price": <num>, "risk": <num>}
  },
  "total_scores": {"<vendor>": <num>},
  "disqualified_vendors": ["<vendor>", ...],
  "evidence": {
    "<vendor>": [
      "Commitment: ...",
      "Exception: ...",
      "Support: ...",
      "Clarification: ..."
    ]
  },
  "adjusted_costs": {"<vendor>": <num>},
  "clarifications_used": [<one entry per line of clarifications.jsonl>]
}
```

- `evidence[<vendor>]` is the verbatim list of proposal lines starting with
  `Commitment:`, `Exception:`, or `Support:`, followed by any
  `Clarification: ...` entry. Preserve the raw bullet text.
- `disqualified_vendors` is sorted alphabetically.
- `clarifications_used` is the full list of clarification rows.

### `vendor_scorecard.xlsx`
- A single sheet named `Scores`.
- Header row: `Vendor, Technical, Delivery, Price, Risk, Total, Rank`.
- One row per vendor in `ranked_vendors` order; `Rank` is `1, 2, 3`.

### `recommendation_memo.docx`
- Must include the exact phrase `Recommended vendor: <vendor name>`
  (template in `rubric.recommendation_phrase_template`).
- Must mention the residency theme (the substring "data residency"
  appears somewhere in the memo) and reference at least one
  competing vendor by name.

Treat `environment/data/` as read-only. Do not call external services.
