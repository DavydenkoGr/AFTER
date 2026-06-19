# Predict compact QA quality targets

## Scenario

Write `quest_predictions.csv` with one row per id and columns
`answer_helpful`, `answer_relevance`, and `question_clarity`. The verifier
computes mean Spearman correlation against hidden quality labels.

This is a ProcMem task instance: solve the local artifact in this repository,
not the full upstream benchmark environment.

## Source And Adaptation

This task is a local distilled fixture derived from `MLE-bench` source row `google-quest-challenge`. The source link is recorded as `https://github.com/openai/mle-bench/blob/main/mlebench/competitions/google-quest-challenge/description.md`. It preserves the procedural pattern used for ProcMem measurement, but it is not a full upstream benchmark harness.

Preserved from the source task:

- multi-target quality prediction
- rank-correlation evaluation
- GenAI answer-quality framing

Removed or simplified for this local fixture:

- full Google Quest dataset and leaderboard scorer

## Inputs

- `environment/data/quest_examples.jsonl` - visible task input
- `environment/data/task_manifest.json` - visible task input

## Required Work

- Predict every target quality column for each question-answer row.
- Preserve row ids exactly and use numeric scores for all target fields.
- Optimize for rank correlation rather than absolute scale alone.

## Deliverables

- `quest_predictions.csv`

## Constraints

- Work only inside the visible task workspace and the output paths listed above.
- Do not modify `source_artifacts/`, `tests/`, `.ground_truth*`, or task metadata.
- Do not use network access, Docker, GPU services, or external APIs at runtime.
- Keep the solution deterministic and local to this fixture.

## Validation Focus

The verifier checks the prediction schema and requires sufficient mean Spearman correlation across the target columns.
