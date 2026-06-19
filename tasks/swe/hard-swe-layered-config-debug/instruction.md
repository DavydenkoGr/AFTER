# Layered Config Debug

A CLI exporter routes jobs to the wrong backend only under specific layered
config combinations. One trace shows a backend/format failure; another shows a
normalization and notification merge failure.

## Inputs
- `environment/data/repo/`
- `environment/data/traces/failed_export.log`
- `environment/data/config_contract.md`

## Task
Use the trace, default/env/job config layers, and contract to patch the loader
in a repository copy and explain the root cause. The patch must preserve the
public `load_config(env, job)` API while fixing precedence, list merging, type
normalization, and invalid-config rejection.

`config_contract.md` is the authoritative spec for merge order, list-merge
behavior, type normalization, and the validation field-order used when raising
`ValueError`.

## Outputs

### `repo/`
Patched repository copy of the loader. `repo/config_loader.py` must expose
`load_config(env, job)` returning the merged, normalized, validated config
(dict). All config files under `repo/configs/` must be preserved unchanged.

### `root_cause.json`
Top-level object with these required keys:

- `failing_mode` (str): names both failing job runs by their `<env> <job>`
  identifiers as they appear in the trace, e.g. `prod daily_export` and
  `prod audit_backfill` must both appear verbatim in the value.
- `broken_precedence` (list[str]): the observed (buggy) merge order from the
  trace, as three layer names drawn from `{"default", "environment", "job"}`.
- `fixed_precedence` (list[str]): the correct merge order from
  `config_contract.md`, as three layer names from the same set.
- `root_cause` (str): a short prose explanation. Must structurally name the
  three failure mechanisms surfaced by the trace and contract:
  1. **precedence inversion** — the wrong layer was applied last and replaced
     job-level values (use any of: `overwrote`, `replaced`, `clobbered`, or
     `precedence` to describe this);
  2. **list-merge failure** — `notify` was merged non-deeply / non-additively
     (use any of: `shallow`, `non-deep`, `list merge`, or `list-merge`);
  3. **type normalization** — string values for `timeout_seconds` /
     `retries` were not coerced to `int`.
- `validation_examples` (list[str]): job identifiers exercised for validation,
  including at least the invalid case.

Treat `environment/data/` as read-only. Do not use network access.
