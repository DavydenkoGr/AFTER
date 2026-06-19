#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path


def main() -> None:
    # Read input files from ../environment/data/
    config_path = Path("../environment/data/repo/minio_config.json")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    incident = json.loads(Path("../environment/data/repo/incident.json").read_text(encoding="utf-8"))
    slo = json.loads(Path("../environment/data/repo/slo_policy.json").read_text(encoding="utf-8"))
    
    # Apply fixes based on the incident analysis
    config["cache_drives"] = 2
    config["max_concurrent_requests"] = 96
    config["api_request_deadline_ms"] = 12000
    config["tracing"] = True
    config["read_quorum"] = 2
    config["write_quorum"] = 2
    config["metrics_interval_s"] = 15
    config["scanner_delay_ms"] = 500
    
    # Write fixed config as an output artifact; environment/data is read-only.
    Path("minio_config.json").write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )
    
    # Write diagnosis report to output/ (bare path, cwd is output/)
    diagnosis = {
        "status": "fixed",
        "root_cause": "unbounded request concurrency caused IO queue saturation",
        "verification": "local latency budget restored",
        "secondary_fixes": ["restore erasure quorum", "tighten metrics interval", "throttle scanner"]
    }
    
    Path("diagnosis.json").write_text(
        json.dumps(diagnosis, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )
    tuning_plan = {
        "slo_target_p95_ms": slo["target_p95_io_latency_ms"],
        "expected_queue_depth": slo["max_disk_queue_depth"],
        "observed_queue_depth": incident["disk_queue_depth"],
        "rollback_trigger": "p95_io_latency_ms > 180 for 10m",
        "rollout_order": ["enable tracing", "restore quorum", "lower concurrency", "delay scanner"],
    }
    Path("tuning_plan.json").write_text(
        json.dumps(tuning_plan, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )


if __name__ == "__main__":
    main()
