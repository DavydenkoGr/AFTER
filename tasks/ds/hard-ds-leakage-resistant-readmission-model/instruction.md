# Leakage-Resistant Readmission Model

Build deterministic readmission predictions from messy event tables. Some columns
look predictive but are post-discharge leakage.

## Inputs
- `environment/data/train_events.csv`
- `environment/data/holdout_events.csv`
- `environment/data/encounter_metadata.csv`
- `environment/data/diagnosis_events.csv`
- `environment/data/data_dictionary.md`
- `environment/data/timeline_rules.md`

## Task
Inspect the dictionary and timeline rules, identify leakage, join the metadata
and diagnosis sources, build a deterministic preprocessing/modeling pipeline,
and emit predictions plus a feature audit. Count only pre-discharge diagnosis
events when deriving diagnosis features.

## Output schemas

Your CWD is already `<task_root>/output/`. Write every output as a bare
filename — never use an `output/` prefix.

### `predictions.csv`
Columns (header required, in this order):
- `patient_id` — every patient that appears in `holdout_events.csv`, set-equal to it.
- `readmission_probability` — float in the closed interval `[0.0, 1.0]`.

### `feature_audit.json`
A single JSON object with these required keys:
- `used_features` — list of feature column names actually fed to the model. Must
  include all allowed predictors from `data_dictionary.md` (`age`,
  `prior_visits`, `chronic_flag`, `admission_lab_score`, `ed_visits_90d`) plus
  at least one feature derived from pre-discharge `RISK*` diagnosis events
  (any column name that aggregates pre-discharge risk diagnoses is acceptable,
  for example `risk_dx_pre_count`, `pre_risk_dx`, or similar — the name must
  contain the substring `risk` and signal pre-discharge aggregation).
- `forbidden_features_removed` — list of source-column or token names that were
  identified as leakage and excluded. Must list at least every leakage source
  named in `data_dictionary.md` (`post_discharge_call_count`,
  `discharge_disposition_code`, `readmitted_30d`) and must additionally include
  the tokens `post_discharge_diagnosis_count` (the post-discharge diagnosis
  aggregate you must NOT compute) and `FOLLOWUP` (a `diagnosis_code` that
  appears only after discharge and must be excluded from features).
- `joined_sources` — list of CSV filenames whose columns were joined into the
  modeling frame. Must include both `encounter_metadata.csv` and
  `diagnosis_events.csv`.

### `model_card.json`
A single JSON object with these required keys:
- `reproducible` — boolean literal `true`. The pipeline must be deterministic
  (fixed seed, no nondeterministic threads).
- `training_rows` — integer, equal to the number of data rows (excluding header)
  in `environment/data/train_events.csv`.
- `holdout_rows` — integer, equal to the number of data rows (excluding header)
  in `environment/data/holdout_events.csv`.

## Quality bar
The holdout ROC-AUC of `readmission_probability` against the true held-out
readmission outcomes must clear `0.90`. This is achievable from the allowed
predictors alone; using any leakage feature is forbidden even if it raises AUC.
