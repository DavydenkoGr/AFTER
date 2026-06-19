# Plugin Query Refactor

A local analytics plugin registry duplicates SQL permission filters across three
plugins. A policy update changes visibility semantics around confidential rows,
archived rows, private ownership, and suspended memberships, but the public
plugin API must stay stable.

## Inputs
- `environment/data/repo/`
- `environment/data/policy_update.md`
- `environment/data/sample_workspace.sqlite`

## Task
Inspect plugin behavior and SQLite fixtures, read the policy update, patch or
refactor the repository copy, and produce a migration note listing preserved
contracts.

`policy_update.md` is the authoritative spec for visibility rules and the
public-API contract. Note in particular that `audit_events(db, user_id)` must
now take and consult `user_id` — it is no longer a global feed.

## Outputs

### `repo/`
Patched repository copy. `repo/plugins.py` must expose three module-level
functions implementing the policy:

- `visible_tasks(db_path, user_id)` -> list of `{id, title, visibility}` dicts.
- `visible_documents(db_path, user_id)` -> list of `{id, title, visibility}` dicts.
- `audit_events(db_path, user_id)` -> list of `{id, event_type, visibility}` dicts.

Each return list must be sorted ascending by `id`.

### `plugin_migration_note.json`
Top-level object with exactly these three keys (in this order):

- `preserved_apis` (list[str]): the public plugin API names whose return shape
  is kept stable, listed in the order they appear above:
  `["visible_tasks", "visible_documents", "audit_events"]`.
- `policy_changes` (list[str]): one bullet per policy concept newly enforced.
  At minimum the list must include items that explicitly name each of the
  policy keywords `confidential`, `archived`, and `suspended` so the rule
  per concept is auditable.
- `query_invariants` (list[str]): one bullet per cross-cutting invariant the
  refactor must preserve. At minimum include an item containing the phrase
  `stable serialized fields` (the serialized columns per API are unchanged),
  plus invariants for `sorted by id` ordering and the row-visibility rules.

Treat `environment/data/` as read-only. Do not use network access.
