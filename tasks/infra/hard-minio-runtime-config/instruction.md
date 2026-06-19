# Repair compact MinIO runtime latency config

## Scenario

Use `environment/data/repo/minio_config.json` and the incident fixture to
prepare a repaired MinIO runtime config. Do not edit the input file in place;
write the fixed config and diagnosis as deliverables. The result should address
the latency incident through cache, concurrency, timeout, and tracing settings.

## Inputs

- `environment/data/repo/` - directory with visible fixture files:
  - `minio_config.json` - current (broken) MinIO runtime settings
  - `incident.json` - observed incident metrics
    (`p95_io_latency_ms`, `disk_queue_depth`, `erasure_warnings`,
    `metrics_gap_minutes`)
  - `workload_profile.json` - workload shape and tenant
    (`peak_rps`, `small_object_percent`, `background_scanner`, `tenant`)
  - `slo_policy.json` - latency, queue, quorum, and metrics constraints
    (`target_p95_io_latency_ms`, `max_disk_queue_depth`,
    `min_erasure_quorum`, `max_metrics_gap_seconds`)
- `environment/data/task_manifest.json` - visible task input

## Required Work

- Inspect the local configuration fixture.
- Identify the configuration values causing the latency incident.
- Write the repaired config and a short diagnosis artifact. Preserve the
  latency fix while also restoring quorum safety, metrics freshness, and scanner
  throttling implied by the incident fixture.

## Deliverables

All three files must be written under `output/` (paths below are relative
to `output/`).

### `minio_config.json`

Same set of keys as the input config (`cache_drives`,
`max_concurrent_requests`, `api_request_deadline_ms`, `tracing`,
`read_quorum`, `write_quorum`, `metrics_interval_s`, `scanner_delay_ms`).
Pick values that:

- bring the runtime within the constraints in `slo_policy.json`
  (queue depth, quorum, metrics freshness),
- enable diagnostic tracing,
- throttle the background scanner so it stops competing for IO.

### `diagnosis.json`

```json
{
  "status":          "fixed",
  "root_cause":      "<short sentence diagnosing the primary fault>",
  "verification":    "<short sentence>",
  "secondary_fixes": [
    "restore erasure quorum",
    "tighten metrics interval",
    "throttle scanner"
  ]
}
```

- `status` must equal the literal string `"fixed"`.
- `root_cause` must be a short sentence that mentions request
  *concurrency* as the primary fault (the incident shows the IO queue
  saturating well above `slo_policy.max_disk_queue_depth`).
- `secondary_fixes` must contain at minimum the three literal phrases
  shown above (these correspond to the three secondary regressions
  visible in `incident.json` vs `slo_policy.json`: quorum below
  `min_erasure_quorum`, metrics gap above `max_metrics_gap_seconds`,
  and an aggressive background scanner).

### `tuning_plan.json`

```json
{
  "slo_target_p95_ms":     <int>,
  "expected_queue_depth":  <int>,
  "observed_queue_depth":  <int>,
  "rollback_trigger":      "<string mentioning p95 latency and a duration>",
  "rollout_order":         [ "<step>", ... ]
}
```

- `slo_target_p95_ms` must equal `slo_policy.json → target_p95_io_latency_ms`.
- `expected_queue_depth` must be `<= slo_policy.json → max_disk_queue_depth`.
- `rollback_trigger` is a short string describing the regression
  trip-wire: it must mention `p95_io_latency_ms`, a numeric threshold
  (in ms), and a time window (e.g. `"<N>m"`).

## Constraints

- Treat `environment/data/` as read-only input data.
- Do not use network access, Docker, GPU services, or external APIs at runtime.
- Keep the solution deterministic and local to this fixture.

## Validation Focus

The verifier checks the repaired configuration values and the generated
diagnosis report for the expected runtime behavior.
