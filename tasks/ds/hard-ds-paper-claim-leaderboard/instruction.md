# Paper Claim Leaderboard

Given local method PDFs, a claims table, model outputs, and a rubric, audit which
benchmark claims are supported and compute a corrected leaderboard.

## Inputs
- `environment/data/papers/` — one PDF per method.
- `environment/data/claims.csv` — columns `claim_id,method,claim`.
- `environment/data/paper_metadata.csv` — columns
  `method,pdf,reported_split,alias`. The `pdf` column is a bare filename
  (no directory prefix) and identifies the method's PDF inside
  `environment/data/papers/`.
- `environment/data/model_outputs.jsonl` — one JSON object per line, fields
  `method,task,metric,value`.
- `environment/data/rubric.md` — leaderboard scoring formula and the
  public-vs-private split rule.

## Task
Extract evidence from PDFs, align claims to paper metadata, model-output metrics
and rubric rules, mark claims supported/contradicted/not-found, and compute the
corrected ranking. Treat public/private split claims as contradicted when the
metadata or PDF text says the evidence came from a private validation split.

## Verdict vocabulary
For every claim, assign exactly one verdict:
- `supported` — the PDF text or `model_outputs.jsonl` contains the same metric
  value as the claim (within numerical equality of the printed decimals).
- `contradicted` — the PDF, metadata, or model outputs disagree with the
  claimed value, OR the claim asserts evaluation on the public split while
  either `paper_metadata.reported_split` is not `public` or the PDF body says
  the evidence came from a private validation split.
- `not_found` — neither the PDF nor `model_outputs.jsonl` reports the
  claimed metric for that method (e.g. the paper explicitly says "does not
  report TaskB").

## Output schemas

Your CWD is already `<task_root>/output/`. Write every output as a bare
filename — never use an `output/` prefix.

### `claim_audit.json`
A single top-level JSON object with one key, `claims`, mapping to a list. Each
list element is one claim object with these required keys:
- `claim_id` — string, copied verbatim from `claims.csv`.
- `method` — string, copied verbatim from `claims.csv`.
- `verdict` — one of `supported`, `contradicted`, `not_found`.
- `citations` — list of PDF filenames that contain the evidence for this
  claim, each entry a bare filename (e.g. `method_alpha.pdf`) with no
  `papers/` prefix and no directory components. Always include the method's
  own PDF.
- `citation_pages` — non-empty list of 1-indexed integer page numbers inside
  the cited PDFs where the evidence appears.
- `evidence_excerpt` — non-empty string with a short excerpt of the PDF text
  that justifies the verdict. For any claim whose verdict is `contradicted`
  because of a private/public split mismatch, the excerpt must include the
  literal substring `private validation split`.
- `reported_split` — string, the value of `reported_split` from
  `paper_metadata.csv` for that method (e.g. `public`, `private_validation`).

### `leaderboard.csv`
Header row exactly `rank,method,score`. One row per method in
`model_outputs.jsonl`, sorted by descending score and tie-broken per the rubric.
- `rank` — 1-indexed integer starting at `1` for the top method.
- `method` — string, the method name.
- `score` — numeric, the rubric score (`0.6 * TaskA accuracy + 0.4 * TaskB F1`
  per `rubric.md`).
