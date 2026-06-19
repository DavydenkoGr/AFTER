# Stratified Experiment Audit

Audit an A/B experiment where aggregate lift conflicts with segment behavior.
An Excel workbook defines strata, exclusion rules, and pre-period covariates.

## Inputs
- `environment/data/exposures.csv` — one row per exposed user with `user_id`,
  `variant`, `segment`, `bot_flag`, `pre_period_value`.
- `environment/data/conversions.csv` — one row per user with `converted` (0/1)
  and `revenue`.
- `environment/data/assignment_log.csv` — append-only assignment events; the
  same `user_id` may appear with different `assigned_variant` values, which
  flags an assignment conflict.
- `environment/data/segment_metadata.xlsx` — sheets `Strata` (segment →
  `target_weight`) and `Exclusions` (rule → value).
- `environment/data/experiment_plan.md` — primary metric, exclusion policy,
  SRM threshold, stratification weights, and CUPED covariate.

## Task
Reconcile exposure, conversion, assignment-log, and segment metadata. Detect SRM,
bot exclusions, and conflicting assignments; compute stratified and
CUPED-adjusted estimates; and produce machine-readable plus workbook summaries.

## Output schemas

Your CWD is already `<task_root>/output/`. Write every output as a bare
filename — never use an `output/` prefix.

### `experiment_audit.json`
A single JSON object with these required keys:
- `excluded_users` — sorted list of all `user_id` strings dropped from analysis
  (the union of bot users and users with conflicting assignments).
- `assignment_conflicts` — sorted list of `user_id` strings that appear in
  `assignment_log.csv` with more than one distinct `assigned_variant`.
- `srm_flag` — JSON boolean. `true` iff `|treatment_share - 0.5|` exceeds the
  threshold given in `experiment_plan.md`, computed after exclusions.
- `treatment_share` — float in `[0, 1]`, the share of clean (non-excluded)
  users assigned to the `treatment` variant.
- `segment_lift` — object mapping each segment name in
  `segment_metadata.xlsx!Strata` to the per-segment lift (treatment conversion
  rate minus control conversion rate) on clean data.
- `stratified_lift` — float, the weighted sum of `segment_lift` values using the
  `target_weight` column from `segment_metadata.xlsx!Strata`.
- `cuped_adjusted_lift` — float, the stratified lift after CUPED adjustment
  with `pre_period_value` as the covariate.

### `experiment_audit.xlsx`
A workbook with exactly these three sheet names:
- `Summary` — two columns `metric` and `value`. Header row is `metric,value`,
  followed by one row per metric. At minimum the sheet must contain rows for
  `srm_flag` and `cuped_adjusted_lift` (additional metrics like
  `treatment_share`, `stratified_lift` are recommended).
- `Segments` — columns `segment`, `lift`, `weight`. One row per segment defined
  in `segment_metadata.xlsx!Strata`.
- `Exclusions` — columns `user_id`, `reason`. One row per excluded user, where
  `reason` is `bot` or `assignment_conflict`.

The JSON and workbook must agree numerically (within rounding) for every shared
metric.
