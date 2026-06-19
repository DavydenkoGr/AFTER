# Infrastructure Migration to Terraform + Monitoring Setup

The file `environment/data/deploy.sh` contains a bash script that manually creates cloud
infrastructure: virtual machines, network, firewall, storage.

The file `environment/data/monitoring_notes.md` contains informal notes about what monitoring is needed.
The files `environment/data/security_requirements.md` and
`environment/data/cost_constraints.json` contain additional operational policy
that must be reflected in the Terraform and migration report.

## Task

You need to convert the manual deploy script into Infrastructure-as-Code and set up monitoring.

## What to do

1. Examine `deploy.sh` and extract all the resources being created.
2. Examine `monitoring_notes.md` and determine what alerts and dashboards are needed.
3. Create the following files:

### `main.tf` — Terraform configuration (JSON format)

Terraform supports JSON syntax (`.tf.json`). Use JSON format for validation.
The configuration must contain:
- All compute instances from the script. Every `google_compute_instance`
  body must include:
  - `machine_type`, `zone`, `tags` (mirroring `deploy.sh`)
  - `labels` — set to the labels object from
    `environment/data/cost_constraints.json` → `required_labels`
  - `service_account` — an object with a `scopes` list that contains the
    scope from `cost_constraints.json` → `service_account_scope`
- VPC network and subnets
- Firewall rules (must preserve `name` and `source_ranges` from `deploy.sh`)
- Storage bucket — must set
  `uniform_bucket_level_access` according to `cost_constraints.json`

Format:
```json
{
  "resource": {
    "google_compute_instance": { ... },
    "google_compute_network": { ... },
    "google_compute_subnetwork": { ... },
    "google_compute_firewall": { ... },
    "google_storage_bucket": { ... }
  }
}
```

### `alerts.yml` — Prometheus alerting rules

At least 4 alerts based on the monitoring notes. Format:
```yaml
groups:
  - name: infrastructure
    rules:
      - alert: AlertName
        expr: "PromQL expression"
        for: "5m"
        labels:
          severity: critical
        annotations:
          summary: "description"
```

### `dashboard.json` — Grafana dashboard

JSON dashboard with panels corresponding to the alerts. Format:
```json
{
  "title": "Infrastructure Dashboard",
  "panels": [
    {
      "title": "Panel Name",
      "type": "graph",
      "targets": [{"expr": "PromQL"}]
    }
  ]
}
```

### `migration_report.json` — migration report

```json
{
  "resources_extracted": 10,
  "alerts_created": 4,
  "dashboard_panels": 4,
  "manual_steps": ["steps that cannot be automated"]
}
```

## Input data

- Deploy script: `environment/data/deploy.sh`
- Monitoring notes: `environment/data/monitoring_notes.md`

### `policy_report.json` — policy/security/cost controls applied

Report which security and cost controls from
`environment/data/security_requirements.md` and
`environment/data/cost_constraints.json` were applied. Required schema:

```json
{
  "required_labels":               { "<key>": "<value>", ... },
  "service_account_scope":         "<scope-url>",
  "bucket_uniform_access":         true,
  "security_requirements_applied": [
    "<short phrase>",
    "<short phrase>",
    "<short phrase>",
    "no public ssh ingress"
  ],
  "manual_policy_review":          [ "<step>", ... ]
}
```

Notes:
- `required_labels` must equal `cost_constraints.json → required_labels`.
- `bucket_uniform_access` must be `true` (enforced by
  `security_requirements.md` and `cost_constraints.json`).
- `security_requirements_applied` must include the literal phrase
  `"no public ssh ingress"` (one of the rules from
  `security_requirements.md` — public ingress limited to HTTP/HTTPS).
  Other entries are free-form.

## Output data

All output files are written under `output/` (paths below are relative
to `output/`).

- `main.tf` — Terraform JSON
- `alerts.yml` — Prometheus alerts
- `dashboard.json` — Grafana dashboard
- `migration_report.json` — report
- `policy_report.json` — policy/security/cost controls applied
