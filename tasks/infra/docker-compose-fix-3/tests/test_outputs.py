"""Tests for INFRA-E2-compose-fix: Docker Compose Config Fix."""
import json
from pathlib import Path

import pytest
import yaml


def test_fixed_yaml_parseable():
    """Fixed docker-compose YAML must be parseable."""
    p = Path("output/docker-compose-fixed.yml")
    assert p.exists(), "docker-compose-fixed.yml not found"
    data = yaml.safe_load(p.read_text())
    assert isinstance(data, dict), "YAML root must be a mapping"
    assert "services" in data, "YAML must have 'services' key"


def test_no_duplicate_host_ports():
    """No two services should map to the same host port."""
    data = yaml.safe_load(Path("output/docker-compose-fixed.yml").read_text())
    host_ports = []
    for svc_name, svc in data["services"].items():
        for port_mapping in svc.get("ports", []):
            port_str = str(port_mapping)
            # Extract host port from "host:container" format
            if ":" in port_str:
                host_port = port_str.split(":")[0]
                host_ports.append((svc_name, host_port))
    # Check for duplicates
    seen = {}
    for svc_name, hp in host_ports:
        if hp in seen:
            pytest.fail(
                f"Port conflict: services '{seen[hp]}' and '{svc_name}' "
                f"both map to host port {hp}"
            )
        seen[hp] = svc_name


def test_postgres_healthcheck():
    """Postgres service must have a healthcheck defined."""
    data = yaml.safe_load(Path("output/docker-compose-fixed.yml").read_text())
    pg = data["services"].get("postgres", {})
    assert "healthcheck" in pg, "postgres service missing healthcheck"
    hc = pg["healthcheck"]
    assert "test" in hc, "healthcheck must have 'test' field"


def test_volume_mounts_valid():
    """All bind-mount volumes must have host:container format (contain colon)."""
    data = yaml.safe_load(Path("output/docker-compose-fixed.yml").read_text())
    for svc_name, svc in data["services"].items():
        for vol in svc.get("volumes", []):
            vol_str = str(vol)
            # Skip named volumes (no path separator at start)
            if vol_str.startswith("./") or vol_str.startswith("/"):
                assert ":" in vol_str, (
                    f"Volume mount in '{svc_name}' missing colon separator: {vol_str}"
                )


def test_redis_restart_policy():
    """Redis service must have a restart policy defined."""
    data = yaml.safe_load(Path("output/docker-compose-fixed.yml").read_text())
    redis = data["services"].get("redis", {})
    assert "restart" in redis, (
        "redis service missing restart policy (expected 'restart: unless-stopped')"
    )


def test_diagnosis_has_four_issues():
    """diagnosis.json must exist and report exactly 4 issues."""
    p = Path("output/diagnosis.json")
    assert p.exists(), "diagnosis.json not found"
    data = json.loads(p.read_text())
    assert isinstance(data, dict), "diagnosis.json must be a JSON object"
    assert "issues" in data, "diagnosis.json must have 'issues' key"
    assert len(data["issues"]) == 4, (
        f"expected 4 issues, got {len(data['issues'])}"
    )
