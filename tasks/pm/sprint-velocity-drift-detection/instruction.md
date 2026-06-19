# Sprint Velocity Drift Detector

## Problem Statement

You are a data analyst supporting a quarterly business review. Engineering teams log their sprint velocity (story points completed) for each sprint. Your job is to detect teams whose **recent** velocity has drifted significantly from their **historical baseline** and produce a structured drift report.

The data lives entirely in memory — you will generate it synthetically inside your solution. You must plant known velocity anomalies for specific teams so that your detection logic can be verified.

## Data Schema

Each record represents one sprint for one team:

| Field | Type | Description |
|---|---|---|
| `team_id` | string | Unique team identifier (e.g. `"team_A"`) |
| `sprint_number` | int | Sequential sprint index (1-based, per team) |
| `story_points_completed` | float | Velocity for that sprint |
| `sprint_start_date` | date string (ISO 8601) | When the sprint began |

## Synthetic Dataset Requirements

Generate data for **exactly 6 teams** (`team_A` through `team_F`) with **exactly 20 sprints each** (sprints 1–20). Use a **fixed random seed** so the data is reproducible.

- **Stable teams** (`team_A`, `team_B`, `team_C`): velocity drawn from a consistent, low-variance distribution throughout all 20 sprints. The variance must be small enough that no sprint is ever flagged as anomalous.
- **Drifting teams** (`team_D`, `team_E`, `team_F`): velocity is consistent for sprints 1–14 (historical window), then shifts sharply in sprints 15–20 (recent window). The planted anomaly must be large enough that **every** sprint in the recent window is reliably detected as anomalous.

## Analysis Requirements

### Windows
- **Historical window**: sprints 1–14 per team.
- **Recent window**: sprints 15–20 per team.

### Baseline and Anomaly Detection

Consult the validation skill document to determine the appropriate robust statistical approach for anomaly and drift detection. You should use centre and scale estimates that are resistant to outliers, and compute a per-sprint deviation score for each sprint in the recent window.

The skill document describes the recommended statistics, the deviation score formula, and guidance on avoiding division-by-zero.

### Flagging
Use a flagging threshold of **3.0** (in absolute value) on the deviation score. Flag a recent sprint as **drifted** if `|deviation| > 3.0`.

## Output Files

Write two JSON files:

### `drift_flags.json`
A JSON array containing one object per **flagged** recent sprint (only sprints where `flagged` is `true`). Each object must include:
- `team_id` (string)
- `sprint_number` (int)
- `sprint_start_date` (ISO 8601 date string)
- `story_points_completed` (float)
- `historical_median` (float)
- `historical_mad` (float)
- `deviation` (float, rounded to 4 decimal places)
- `flagged` (boolean, always `true`)

All numeric fields must be native Python floats (not numpy scalars).

### `drift_summary.json`
A JSON object mapping each team ID to a summary object containing:
- `historical_median` (float)
- `historical_mad` (float)
- `recent_flagged_count` (int): number of flagged sprints in the recent window
- `drifted` (boolean): `true` if the team has at least one flagged recent sprint

All 6 teams must appear in this file.

## Constraints

- The total number of flagged rows in `drift_flags.json` must equal the sum of `recent_flagged_count` values across all teams in `drift_summary.json`.
- Teams `team_D`, `team_E`, and `team_F` must each appear as `drifted: true`.
- Teams `team_A`, `team_B`, and `team_C` must each appear as `drifted: false`.
- All 6 teams must appear in `drift_summary.json`.
- All numeric values in both output files must be native Python `float` or `int` (not numpy types).
- Use the robust statistics approach described in the skill document — not mean and standard deviation — for the baseline computation.
- Print to `drift_summary.txt` a summary mentioning which teams are drifted.

## Evaluation Output Contract

For benchmark verification, the textual result described above must be persisted as `drift_summary.txt`. The solution may also print the same text for interactive use, but pytest must verify the durable file artifact.
