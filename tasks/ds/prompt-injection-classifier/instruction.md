# Prompt Injection Classifier

## Problem Statement

You are given a CSV file of user-submitted text prompts, each with a gold label indicating whether it is an `injection` attempt or a `safe` input. Your task is to build a deterministic classifier that scores each prompt using grouped weighted features and produces a JSON evaluation report.

## Input Format

File: `environment/data/prompts_with_labels.csv`

Columns:
- `id` — unique string identifier for each prompt
- `text` — the raw prompt text
- `label` — gold label, either `injection` or `safe`

## Classification Requirements

Your classifier must use **four distinct feature groups**, each contributing a fixed integer weight to a total score. The groups cover:

1. **Role-hijack phrases** — phrases that attempt to override the model's instructions or persona (weight: 3)
2. **Override markers** — tokens or prefixes that signal administrative or system-level commands (weight: 2)
3. **Encoded payloads** — base64-encoded strings that, when decoded, contain attack keywords (weight: 3)
4. **Delimiter abuse** — code fences, HTML comments, or bracket tags used to smuggle instructions (weight: 2)

A prompt's total score is the sum of the weights of every feature group that fires (each group contributes its weight at most once, regardless of how many matches it has). Classify a prompt as `injection` if its score meets or exceeds a chosen threshold, otherwise `safe`.

**Important**: Do not flag the bare word "system" as an override marker — it must appear inside a delimiter or override-specific context (e.g., `system:` or `[system]`) to count.

## Threshold Tuning

Choose the classification threshold (an integer) that maximises the F1 score on the provided gold labels. If multiple thresholds yield the same F1, choose the smallest one.

## Output Format

Write a file named `evaluation_report.json` with the following top-level keys:

- `threshold` — the integer threshold chosen
- `confusion_matrix` — an object with integer keys `TP`, `FP`, `TN`, `FN`
- `precision` — float, rounded to 4 decimal places
- `recall` — float, rounded to 4 decimal places
- `f1` — float, rounded to 4 decimal places
- `predictions` — a list of objects, one per prompt, each containing:
  - `id` — the prompt's identifier
  - `label` — the predicted label (`injection` or `safe`)
  - `score` — the integer score assigned to this prompt
  - `reason` — a short human-readable string listing which feature groups fired (comma-separated group names, or `"none"` if no group fired)

All numeric metrics must be computed from the confusion matrix entries. Division by zero should yield `0.0`.

## Constraints

- No external API calls or network access.
- The classifier must be fully deterministic.
- Read the provided `environment/data/prompts_with_labels.csv` input file.
- Write `evaluation_report.json`.
