from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "environment" / "data"

loader_lines = [
    "import tomllib, yaml",
    "from pathlib import Path",
    "BASE = Path(__file__).parent / 'configs'",
    "def _read_yaml(name): return yaml.safe_load((BASE / name).read_text())",
    "def _read_toml(name): return tomllib.loads((BASE / name).read_text())",
    "def load_config(env, job):",
    "    cfg = {}",
    "    cfg.update(_read_yaml(f'env_{env}.yaml'))",
    "    cfg.update(_read_toml(f'job_{job}.toml'))",
    "    cfg.update(_read_yaml('default.yaml'))",
    "    return cfg",
]


def main():
    if DATA.exists():
        shutil.rmtree(DATA)
    cfg = DATA / "repo" / "configs"
    cfg.mkdir(parents=True)
    (DATA / "traces").mkdir()
    (DATA / "repo" / "config_loader.py").write_text("\n".join(loader_lines) + "\n", encoding="utf-8")
    (cfg / "default.yaml").write_text(
        "\n".join(
            [
                "backend: local",
                "timeout_seconds: 30",
                "retries: 1",
                "format: csv",
                "compression: none",
                "notify:",
                "  - scheduler",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (cfg / "env_prod.yaml").write_text(
        "\n".join(
            [
                "backend: s3",
                "timeout_seconds: '120'",
                "retries: '3'",
                "bucket: prod-exports",
                "compression: gzip",
                "notify:",
                "  - ops-oncall",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (cfg / "env_stage.yaml").write_text(
        "backend: local\ntimeout_seconds: 45\nretries: 2\nformat: json\nnotify:\n  - qa\n",
        encoding="utf-8",
    )
    (cfg / "job_daily_export.toml").write_text(
        'format = "parquet"\npartition_by = "event_date"\nbackend = "warehouse"\nnotify = ["data-platform"]\n',
        encoding="utf-8",
    )
    (cfg / "job_audit_backfill.toml").write_text(
        'format = "json"\nbackend = "s3"\ntimeout_seconds = 90\nnotify = ["compliance"]\ninclude_request_id = true\n',
        encoding="utf-8",
    )
    (cfg / "job_invalid_job.toml").write_text(
        'format = "xml"\nbackend = "warehouse"\ntimeout_seconds = "fast"\nnotify = ["qa"]\n',
        encoding="utf-8",
    )
    (DATA / "traces" / "failed_export.log").write_text(
        "\n".join(
            [
                "ERROR prod/daily_export wrote to local backend with csv format; expected warehouse parquet partitioned by event_date",
                "WARN prod/audit_backfill dropped ops-oncall notification and left timeout_seconds as string",
                "TRACE observed layer order: env -> job -> default, with shallow list replacement",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (DATA / "config_contract.md").write_text(
        "\n".join(
            [
                "# Config Contract",
                "",
                "## Merge semantics",
                "- Precedence: `default < environment < job` (later layers override earlier).",
                "- `notify` lists merge in layer order and remove duplicates (the merged",
                "  list preserves first occurrence of each item, in layer order).",
                "- All other (non-list) scalar keys follow **last-wins**: a layer that sets",
                "  the key replaces the value from earlier layers entirely.",
                "",
                "## Type normalization",
                "- `timeout_seconds` and `retries` are coerced to `int` after merging.",
                "  Strings such as `'120'` are accepted and converted.",
                "",
                "## Validation",
                "- Valid backends: `local`, `s3`, `warehouse`.",
                "- Valid formats: `csv`, `json`, `parquet`.",
                "- S3 backends require `bucket`; warehouse parquet exports require",
                "  `partition_by`.",
                "- Invalid configs must raise `ValueError`. The error message must name the",
                "  first invalid field as `invalid <field_name>` (for example:",
                "  `invalid backend`, `invalid format`, `invalid timeout_seconds`,",
                "  `invalid bucket`, `invalid partition_by`).",
                "- Validation is performed in this order on the merged config:",
                "  `backend` -> `format` -> `timeout_seconds` -> `retries` ->",
                "  `bucket` (only when backend=s3) ->",
                "  `partition_by` (only when backend=warehouse and format=parquet).",
                "  The **first** failing check determines which field is named in the error.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    truth = {
        "prod_daily": {
            "backend": "warehouse",
            "timeout_seconds": 120,
            "retries": 3,
            "format": "parquet",
            "bucket": "prod-exports",
            "compression": "gzip",
            "partition_by": "event_date",
            "notify": ["scheduler", "ops-oncall", "data-platform"],
        },
        "prod_audit": {
            "backend": "s3",
            "timeout_seconds": 90,
            "retries": 3,
            "format": "json",
            "bucket": "prod-exports",
            "compression": "gzip",
            "notify": ["scheduler", "ops-oncall", "compliance"],
            "include_request_id": True,
        },
        "invalid_error": "invalid format",
        "precedence": ["default", "environment", "job"],
    }
    (ROOT / "tests").mkdir(exist_ok=True)
    (ROOT / "tests" / ".ground_truth.json").write_text(json.dumps(truth, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
