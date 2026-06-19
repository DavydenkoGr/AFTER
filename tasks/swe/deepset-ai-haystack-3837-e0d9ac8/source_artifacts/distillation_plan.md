# Distillation plan: Warn only on unusually long preprocessed documents

This task is a compact local ProcMem fixture derived from the pinned source row.
It is not a full upstream benchmark harness.

## Preserved

- long-document warning is emitted after preprocessing
- threshold is configurable per PreProcessor instance
- normal-length documents do not produce warning noise

## Removed

- full Haystack Document model and pipeline stack
- unrelated preprocessor splitting modes outside the length audit invariant

## Publication note

- Source license field: `Apache-2.0`
- Import strategy: `distill_fixture`
- Label as adapted/distilled in release tables.
