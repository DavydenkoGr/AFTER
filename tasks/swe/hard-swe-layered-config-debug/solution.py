from __future__ import annotations

import json
import shutil
from pathlib import Path

DATA = Path("../environment/data")

patch_lines = [
    "import tomllib, yaml",
    "from pathlib import Path",
    "BASE = Path(__file__).parent / 'configs'",
    "VALID_BACKENDS = {'local', 's3', 'warehouse'}",
    "VALID_FORMATS = {'csv', 'json', 'parquet'}",
    "def _read_yaml(name): return yaml.safe_load((BASE / name).read_text()) or {}",
    "def _read_toml(name): return tomllib.loads((BASE / name).read_text())",
    "def _merge(base, layer):",
    "    out = dict(base)",
    "    for key, value in layer.items():",
    "        if key == 'notify':",
    "            merged = list(out.get(key, []))",
    "            for item in value:",
    "                if item not in merged: merged.append(item)",
    "            out[key] = merged",
    "        else:",
    "            out[key] = value",
    "    return out",
    "def _to_int(cfg, key):",
    "    try: cfg[key] = int(cfg[key])",
    "    except (KeyError, TypeError, ValueError): raise ValueError(f'invalid {key}')",
    "def _validate(cfg):",
    "    if cfg.get('backend') not in VALID_BACKENDS: raise ValueError('invalid backend')",
    "    if cfg.get('format') not in VALID_FORMATS: raise ValueError('invalid format')",
    "    _to_int(cfg, 'timeout_seconds'); _to_int(cfg, 'retries')",
    "    if cfg['backend'] == 's3' and not cfg.get('bucket'): raise ValueError('invalid bucket')",
    "    if cfg['backend'] == 'warehouse' and cfg.get('format') == 'parquet' and not cfg.get('partition_by'): raise ValueError('invalid partition_by')",
    "def load_config(env, job):",
    "    cfg = {}",
    "    for layer in (_read_yaml('default.yaml'), _read_yaml(f'env_{env}.yaml'), _read_toml(f'job_{job}.toml')):",
    "        cfg = _merge(cfg, layer)",
    "    _validate(cfg)",
    "    return cfg",
]


def main():
    shutil.copytree(DATA / "repo", "repo", dirs_exist_ok=True)
    Path("repo/config_loader.py").write_text("\n".join(patch_lines) + "\n", encoding="utf-8")
    report = {
        "failing_mode": "prod daily_export and prod audit_backfill",
        "broken_precedence": ["environment", "job", "default"],
        "fixed_precedence": ["default", "environment", "job"],
        "root_cause": "default layer was applied last and overwrote job backend, format, and partition settings; list values were shallow-replaced instead of merged and numeric strings were not normalized",
        "validation_examples": ["prod/daily_export", "prod/audit_backfill", "prod/invalid_job"],
    }
    Path("root_cause.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
