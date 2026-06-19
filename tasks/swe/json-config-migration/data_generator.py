#!/usr/bin/env python3
import json
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

v1_config = {
    "database.host": "localhost",
    "database.port": 5432,
    "database.name": "appdb",
    "database.user": "admin",
    "database.password": "s3cr3t",
    "database.ssl": True,
    "cache.ttl": 300,
    "cache.max_size": 1024,
    "cache.enabled": True,
    "logging.level": "INFO",
    "logging.file": "/var/log/app.log",
    "logging.rotate": False,
    "server.host": "0.0.0.0",
    "server.port": 8080,
    "server.workers": 4,
    "server.timeout": 30.5
}

with open(_ENV_DATA / "v1_config.json", "w") as f:
    json.dump(v1_config, f, indent=2, sort_keys=True)

print("Created: v1_config.json")
print(f"  Keys: {len(v1_config)}")
print(f"  Domains: {sorted(set(k.split('.')[0] for k in v1_config))}")
