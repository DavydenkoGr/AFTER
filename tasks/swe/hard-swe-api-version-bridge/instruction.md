# API Version Bridge

A local Python service fixture partially mixes v1 and v2 response shapes.

## Inputs
- `environment/data/repo/`
- `environment/data/openapi_v1.json`
- `environment/data/v2_migration_note.md`
- `environment/data/client_examples/`

## Task
Inspect current endpoint behavior, compare it with the v1 spec, v2 migration
note, and both client examples, then patch the repository copy and explain the
compatibility boundary. Preserve list and detail routes, filtering, pagination,
field aliases, and structured errors across both API versions.

Read `v2_migration_note.md` for the canonical contract: paths, field shapes,
v1 dollar conversion, pagination (`next_cursor` format), and the error-code
vocabulary.

## Outputs

### `repo/`
Patched repository copy. `repo/service.py` must expose `handle_request(path, params)`
returning the documented v1/v2 shapes for list and detail endpoints, applying
the documented filter/pagination/error semantics.

### `compatibility_report.json`
Top-level object with the following keys (all required):

- `preserved_versions` (list[str]): the API versions kept live, in the order
  `["v1", "v2"]`.
- `supported_paths` (list[str]): all routes the service answers. Must include
  both list paths and the templated detail paths, e.g. `/v1/orders/{id}` and
  `/v2/orders/{order_id}` exactly as written in the v1 spec and v2 note.
- `pagination` (object): `{"default_page_size": <int>, "max_page_size": <int>}`,
  matching the values stated in the v2 migration note.
- `field_aliases` (object): mapping `v1_field -> v2_field` (alias direction:
  v1 legacy name on the **left**, v2 canonical name on the **right**) for every
  v1 alias listed in the migration note.
- `filters` (list[str]): the query-parameter names accepted as the state filter.
- `error_shape` (object): an example of the error envelope keys
  (`code`, `message`, `request_id`).

Treat `environment/data/` as read-only. Do not use network access.
