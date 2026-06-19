# mlflow__mlflow.93dab383.test_scorers.63dc8c7a.lv1

## Scenario

You are given a localized MLflow repository fixture in `environment/data/repo`.
The fixture is MLflow's **GenAI evaluation harness** — the CLI and Python
surfaces that register custom scorers and LLM-as-judge factories so they can
score model outputs during evaluation runs. A mutation patch removed the
implementation. Restore the missing source so the harness behaves correctly:
the `scorer` decorator and `list_scorers` are the public scorer API,
`make_judge` is the LLM-judge factory, the SQLite tracking store persists
scorer registrations, and the `mlflow scorers` CLI exposes the same surface
to users. The visible CLI test suite is the executable contract — restore
enough source for every test to pass, and produce an audit record describing
the eval-harness surfaces you brought back.

## Inputs

- `environment/data/repo/` — visible MLflow repository fixture (mutated; the
  CLI test file `tests/cli/test_scorers.py` has been removed and several
  source files have been blanked or stripped).
- `environment/data/cli_tests/test_scorers.py` — **read-only copy of the CLI
  test file**. The grader copies this same file back into the working repo
  under `tests/cli/test_scorers.py` and runs `pytest -q tests/cli/test_scorers.py`
  from the repo root. This file is the executable specification for the CLI
  contract — match it.
- `environment/data/repo_manifest.json` — fixture file count.
- `environment/data/scorer_contract.json` — required public surfaces, hidden
  test path, audit schema.

## Required Work

1. Make a **copy** of the repo at `repo/` (do not write into
   `environment/data/repo/`). Your CWD is already `<task_root>/output/`,
   so write outputs as bare filenames — never use an `output/` prefix.
2. Read `environment/data/cli_tests/test_scorers.py` to understand the
   required CLI surface (command group name, option names, env-var names,
   table/JSON output formats, judge registration messages, exception
   match strings).
3. Inspect the mutated source under `repo/mlflow/` — the missing or
   blanked functions live in:
   - `mlflow/cli/scorers.py` — Click command group `scorers` with
     subcommands `list` and `register-llm-judge`.
   - `mlflow/genai/scorers/` — `scorer` decorator, `list_scorers`,
     registration via `register(experiment_id=..., name=...)`.
   - `mlflow/genai/judges/make_judge.py` — `make_judge` factory with
     description support.
   - `mlflow/utils/string_utils.py` — `_create_table` helper used by the
     CLI's table output.
   - `mlflow/cli/traces.py`, `mlflow/experiments.py`, `mlflow/runs.py`,
     `mlflow/store/tracking/sqlalchemy_store.py` and the genai
     `__init__.py` shims — restore so imports resolve and the SQLite
     tracking store accepts the new scorer-registration calls.
4. Restore enough source to make every test in
   `environment/data/cli_tests/test_scorers.py` pass under
   `MLFLOW_TRACKING_URI=sqlite:///...` (no network, no Databricks runtime).
5. Write `scorer_audit.json` (schema below).

## Deliverables

### `repo/`
A patched repository copy at `repo/` (your CWD is already `output/`). The
grader sets `PYTHONPATH` so this directory is the import root, copies
`environment/data/cli_tests/test_scorers.py` into the repo's
`tests/cli/test_scorers.py`, and runs:

```
python3 -m pytest -q tests/cli/test_scorers.py
```

from inside the repo copy, with `MLFLOW_TRACKING_URI` pointed at a local
SQLite file. All tests must pass (exit code 0).

### `scorer_audit.json`

```
{
  "restored_files":      [<repo-relative paths — see canonical list below>],
  "restored_file_count": <int, len(restored_files), must be >= 10>,
  "hidden_tests":        ["tests/cli/test_scorers.py"],
  "required_surfaces":   [<list including the four surfaces below>],
  "input_repo_files":    <int copied from repo_manifest.file_count>,
  "audit_required":      true
}
```

- `restored_files` is checked as a **set** against a canonical list. It must
  equal exactly the repo-relative paths named in section "Required Work"
  step 3 above — the files containing `scorer`, `list_scorers`,
  `make_judge`, `_create_table`, the `mlflow cli scorers` Click group, and
  the SQLite tracking-store glue (`mlflow/cli/scorers.py`,
  `mlflow/genai/scorers/`, `mlflow/genai/judges/make_judge.py`,
  `mlflow/utils/string_utils.py`, `mlflow/cli/traces.py`,
  `mlflow/experiments.py`, `mlflow/runs.py`,
  `mlflow/store/tracking/sqlalchemy_store.py`, and any `__init__.py` shims
  inside `mlflow/genai/`). Order is not load-bearing; missing or extra
  paths fail the audit.
- `required_surfaces` must include `mlflow.genai.scorers`,
  `mlflow.genai.judges.make_judge`, `mlflow cli scorers`,
  `sqlite tracking store`.

## Constraints

- Treat `environment/data/` as read-only.
- No network access, no Docker, no GPU, no external APIs.
- Keep the solution deterministic and local to this fixture.
- Output paths are bare filenames (`repo/`, `scorer_audit.json`) — the
  harness runs your code from `output/`.
