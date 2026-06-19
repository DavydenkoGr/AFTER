# Release Notes Claim Adjudicator

## Problem Statement

A product manager has drafted a set of release notes containing quantitative and qualitative feature claims. Your task is to adjudicate each claim against a closed evidence pack of engineering metrics and produce a structured evidence packet for every claim.

## Input

Your program receives two data structures defined inline (no input files):

### Claims list
A list of 12 plain-English claim strings drawn from a release note draft. Examples of claim forms:
- `"API latency reduced by 40%"` — percentage improvement claim
- `"Supports up to 1000 concurrent users"` — capacity claim
- `"Error rate below 0.5%"` — threshold claim
- `"Throughput increased by 25%"` — directional improvement claim

### Evidence pack
A dictionary mapping metric names (strings) to measured numeric values. The pack is **closed** — you may not consult any source outside it. Example entries:
```
"api_latency_reduction_pct": 42.3
"max_concurrent_users": 950
"error_rate_pct": 0.3
"throughput_increase_pct": 18.7
```

## Processing Rules

For each claim:
1. Parse the claim to identify the metric being asserted and the asserted value or direction.
2. Look up the relevant metric in the evidence pack.
3. Classify the claim with exactly one of these verdicts:
   - **`true_positive`** — the evidence directly supports the claim (measured value meets or exceeds the asserted threshold/direction).
   - **`false_positive`** — the evidence directly contradicts the claim (measured value fails the asserted threshold/direction).
   - **`unverifiable`** — no matching metric exists in the evidence pack, so the claim cannot be decided.
4. Build a structured evidence packet for the claim.

## Output Format

Write a file named `evidence_packets.json` containing a JSON array of exactly 12 objects, one per claim, in the same order as the input claims list. Each object must have these fields:

| Field | Type | Description |
|---|---|---||
| `claim` | string | The original claim text, unchanged |
| `verdict` | string | One of: `true_positive`, `false_positive`, `unverifiable` |
| `matched_evidence` | string or null | The evidence pack key that was matched, or `null` if none |
| `explanation` | string | A human-readable sentence explaining the verdict |

Also write a summary to **`evidence_summary.txt`** in this exact format (one line per verdict type, counts must be integers):
```
true_positive: <N>
false_positive: <N>
unverifiable: <N>
```

## Constraints

- The output array must contain exactly 12 evidence packets.
- Every `verdict` value must be one of the three allowed strings.
- Every packet where `matched_evidence` is not `null` must reference a key that actually exists in the evidence pack.
- Every packet where `verdict` is `unverifiable` must have `matched_evidence` set to `null`.
- The three summary counts must sum to 12.
- All JSON values must be native Python types (no numpy scalars).

## Evaluation Output Contract

For benchmark verification, the textual result described above must be persisted as `evidence_summary.txt`. The solution may also print the same text for interactive use, but pytest must verify the durable file artifact.
