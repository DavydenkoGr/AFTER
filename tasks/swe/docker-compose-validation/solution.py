
import atexit as _sb_atexit
import sys as _sb_sys
from pathlib import Path as _sb_Path


class _SbBenchOutputTee:
    def __init__(self, *streams):
        self._streams = streams

    def write(self, data):
        for stream in self._streams:
            stream.write(data)
        return len(data)

    def flush(self):
        for stream in self._streams:
            stream.flush()

    @property
    def encoding(self):
        return getattr(_sb_sys.__stdout__, "encoding", "utf-8")


def _capture_output(artifact_name):
    output_dir = _sb_Path.cwd() if _sb_Path.cwd().name == "output" else _sb_Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    artifact = output_dir / artifact_name
    stream = artifact.open("w", encoding="utf-8")
    _sb_sys.stdout = _SbBenchOutputTee(_sb_sys.stdout, stream)
    _sb_atexit.register(stream.flush)


if __name__ == "__main__":
    _capture_output('validation_cases.txt')

def validate_compose(compose_dict):
    """
    Validate a parsed docker-compose dict.
    Returns a list of error strings; empty list means valid.
    """
    errors = []
    services = compose_dict.get("services") or {}
    top_volumes = compose_dict.get("volumes") or {}

    REQUIRED_HEALTHCHECK_KEYS = {"test", "interval", "timeout", "retries"}

    for name, svc in services.items():
        if svc is None:
            svc = {}

        # Rule 1: Healthcheck completeness
        if "healthcheck" in svc:
            hc = svc["healthcheck"] or {}
            missing = REQUIRED_HEALTHCHECK_KEYS - set(hc.keys())
            if missing:
                sorted_missing = ", ".join(sorted(missing))
                errors.append(
                    f"Service '{name}' healthcheck missing keys: {sorted_missing}"
                )

        # Rule 2: depends_on with service_healthy requires dependency to have healthcheck
        depends_on = svc.get("depends_on") or {}
        if isinstance(depends_on, list):
            # Simple list form — no condition specified, skip
            pass
        elif isinstance(depends_on, dict):
            for dep, cfg in depends_on.items():
                if isinstance(cfg, dict) and cfg.get("condition") == "service_healthy":
                    dep_svc = services.get(dep) or {}
                    if "healthcheck" not in dep_svc:
                        errors.append(
                            f"Service '{dep}' needs a healthcheck because '{name}' depends on it with service_healthy"
                        )

        # Rule 3: Named volumes must appear in top-level volumes block
        svc_volumes = svc.get("volumes") or []
        for vol_entry in svc_volumes:
            vol_name = None
            if isinstance(vol_entry, str):
                # Bind mounts start with . or /
                if vol_entry.startswith(".") or vol_entry.startswith("/"):
                    continue
                if ":" in vol_entry:
                    vol_name = vol_entry.split(":")[0]
                    # If the source starts with . or / it's a bind mount
                    if vol_name.startswith(".") or vol_name.startswith("/"):
                        continue
                else:
                    # Anonymous volume (just a path, no colon)
                    continue
            elif isinstance(vol_entry, dict):
                source = vol_entry.get("source")
                vol_type = vol_entry.get("type", "volume")
                if vol_type != "volume" or source is None:
                    continue
                vol_name = source

            if vol_name is not None:
                if vol_name not in top_volumes:
                    errors.append(
                        f"Volume '{vol_name}' used by service '{name}' is not declared in top-level volumes"
                    )

    return errors


def print_case(n, errors):
    if not errors:
        print(f"Case {n}: VALID")
    else:
        print(f"Case {n}: INVALID")
        for e in errors:
            print(e)


if __name__ == "__main__":
    # Case 1: Fully valid compose with healthchecks, depends_on, named volumes
    case1 = {
        "version": "3.9",
        "services": {
            "api": {
                "image": "myapp:latest",
                "depends_on": {
                    "db": {"condition": "service_healthy"}
                },
                "healthcheck": {
                    "test": ["CMD", "curl", "-f", "http://localhost:8000/healthz"],
                    "interval": "10s",
                    "timeout": "3s",
                    "retries": 5,
                },
                "volumes": ["appdata:/data"],
            },
            "db": {
                "image": "postgres:15-alpine",
                "healthcheck": {
                    "test": ["CMD-SHELL", "pg_isready -U app"],
                    "interval": "5s",
                    "timeout": "3s",
                    "retries": 10,
                },
                "volumes": ["pgdata:/var/lib/postgresql/data"],
            },
        },
        "volumes": {
            "pgdata": None,
            "appdata": None,
        },
    }
    print_case(1, validate_compose(case1))

    # Case 2: depends_on service_healthy but dependency has no healthcheck
    case2 = {
        "services": {
            "web": {
                "image": "nginx",
                "depends_on": {
                    "cache": {"condition": "service_healthy"}
                },
            },
            "cache": {
                "image": "redis:7",
                # No healthcheck!
            },
        }
    }
    print_case(2, validate_compose(case2))

    # Case 3: Healthcheck missing some required keys
    case3 = {
        "services": {
            "worker": {
                "image": "worker:latest",
                "healthcheck": {
                    "test": ["CMD", "check.sh"],
                    # missing interval, timeout, retries
                },
            }
        }
    }
    print_case(3, validate_compose(case3))

    # Case 4: Named volume not declared at top level
    case4 = {
        "services": {
            "app": {
                "image": "app:latest",
                "volumes": ["mydata:/app/data", "./local:/app/local"],
            }
        },
        "volumes": {
            # mydata is missing!
        },
    }
    print_case(4, validate_compose(case4))

    # Case 5: Multiple errors at once
    case5 = {
        "services": {
            "frontend": {
                "image": "frontend:latest",
                "depends_on": {
                    "backend": {"condition": "service_healthy"}
                },
                "volumes": ["staticfiles:/static"],
            },
            "backend": {
                "image": "backend:latest",
                # No healthcheck — violates depends_on condition
                "healthcheck": {
                    "test": ["CMD", "check"],
                    # missing interval, timeout, retries
                },
                "volumes": ["uploads:/uploads"],
            },
        },
        "volumes": {
            # both staticfiles and uploads are missing
        },
    }
    print_case(5, validate_compose(case5))

    # Case 6: Bind mounts and anonymous volumes should not trigger errors
    case6 = {
        "services": {
            "svc": {
                "image": "svc:latest",
                "volumes": [
                    "./config:/etc/config",
                    "/host/path:/container/path",
                    "/anonymous",
                ],
            }
        }
    }
    print_case(6, validate_compose(case6))

    # Case 7: Long-form volume entry (dict with type and source)
    case7 = {
        "services": {
            "svc": {
                "image": "svc:latest",
                "volumes": [
                    {"type": "volume", "source": "myvolume", "target": "/data"}
                ],
            }
        },
        "volumes": {
            "myvolume": None,
        },
    }
    print_case(7, validate_compose(case7))

    # Case 8: Long-form volume entry missing from top-level
    case8 = {
        "services": {
            "svc": {
                "image": "svc:latest",
                "volumes": [
                    {"type": "volume", "source": "missingvol", "target": "/data"}
                ],
            }
        },
        "volumes": {},
    }
    print_case(8, validate_compose(case8))
