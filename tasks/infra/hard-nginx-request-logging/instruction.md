# Configure Nginx request logging and rate limits

## Scenario

Use `environment/data/repo/benchmark-site.conf` to prepare a repaired Nginx
site config. Do not edit the input file in place; write the fixed config as a
deliverable. The repaired config must define JSON request logging with timing
fields, rate limiting, and a custom 404 location.

## Inputs

- `environment/data/repo/benchmark-site.conf` - current (minimal,
  unprotected) Nginx site config
- `environment/data/repo/traffic_profile.json` - request-id, health,
  connection, and traffic constraints. Schema:
  - `peak_rps` (int) - peak requests per second the site must absorb
  - `expected_request_id_header` (str) - inbound request-id header name
    (e.g. `"X-Request-Id"`); the repaired config must propagate this
    header end-to-end via an Nginx `map` directive that materializes a
    variable used in both the access log and a response `add_header`
  - `max_connections_per_ip` (int) - per-IP connection ceiling for
    `limit_conn`
  - `health_path` (str) - exact path of a low-noise health endpoint
    (e.g. `"/healthz"`); the repaired config must serve it as a
    dedicated `location =` block with `access_log off`
- `environment/data/task_manifest.json` - visible task input

## Required Work

- Inspect the Nginx site configuration in the local repository fixture.
- Add structured request logging, request throttling, connection limiting,
  request-id propagation, and custom 404 behavior as needed.
- Write the repaired config and validation artifact.

## Deliverables

All three files must be written under `output/` (paths below are
relative to `output/`).

### `benchmark-site.conf`

A repaired Nginx site config. It must contain:

- `log_format benchmark_json` with `escape=json`, including the timing
  fields `$request_time` and `$upstream_response_time`, and a
  `"request_id"` JSON field whose value resolves from the inbound
  request-id header
- `limit_req_zone` plus a `limit_req zone=benchmark` directive in the
  proxied location
- `limit_conn_zone` plus a `limit_conn` directive bounded by
  `traffic_profile.max_connections_per_ip`
- A `map $http_x_request_id $<your_var>` block that materializes a
  propagated request-id variable (falling back to `$request_id` when the
  inbound header is empty)
- An `add_header X-Request-Id $<your_var> always` directive in the
  proxied location so the propagated id is returned to clients
- An `error_page 404 /404.html` directive and a matching
  `location = /404.html { internal; ... }` block
- A `location = <health_path>` block (using
  `traffic_profile.health_path`) with `access_log off`

### `validation_result.json`

```json
{
  "status":         "patched",
  "config":         "benchmark-site.conf",
  "added_controls": [
    "<short phrase>",
    "<short phrase>",
    "request id propagation",
    "<short phrase>",
    "<short phrase>"
  ]
}
```

- `status` must equal the literal string `"patched"`.
- `added_controls` is a list of short free-form phrases describing the
  controls added to the config. It must include the literal phrase
  `"request id propagation"` (corresponding to the `map` /
  `add_header X-Request-Id` mechanism).

### `routing_audit.json`

```json
{
  "health_path":            "<string from traffic_profile.health_path>",
  "request_id_header":      "<string from traffic_profile.expected_request_id_header>",
  "max_connections_per_ip": <int from traffic_profile.max_connections_per_ip>,
  "peak_rps":               <int from traffic_profile.peak_rps>
}
```

The values are copied verbatim from `traffic_profile.json` so a reviewer
can confirm the config was actually parameterized against the visible
traffic profile.

## Constraints

- Treat `environment/data/` as read-only input data.
- Do not use network access, Docker, GPU services, or external APIs at runtime.
- Keep the solution deterministic and local to this fixture.

## Validation Focus

The verifier checks the Nginx config for structured request logging, rate
limiting, custom 404 handling, and the expected validation report.
