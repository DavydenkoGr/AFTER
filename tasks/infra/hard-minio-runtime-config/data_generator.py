#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VISIBLE_FILES = {'repo/minio_config.json': '{\n  "cache_drives": 0,\n  "max_concurrent_requests": 256,\n  "api_request_deadline_ms": 30000,\n  "tracing": false,\n  "read_quorum": 1,\n  "write_quorum": 1,\n  "metrics_interval_s": 60,\n  "scanner_delay_ms": 0\n}', 'repo/incident.json': '{\n  "p95_io_latency_ms": 260,\n  "disk_queue_depth": 19,\n  "erasure_warnings": 4,\n  "metrics_gap_minutes": 17\n}', 'repo/workload_profile.json': '{\n  "peak_rps": 850,\n  "small_object_percent": 71,\n  "background_scanner": "aggressive",\n  "tenant": "analytics-prod"\n}', 'repo/slo_policy.json': '{\n  "target_p95_io_latency_ms": 140,\n  "max_disk_queue_depth": 8,\n  "min_erasure_quorum": 2,\n  "max_metrics_gap_seconds": 30\n}'}
GROUND_TRUTH = {'config_path': 'output/minio_config.json', 'required_config': {'cache_drives': 2, 'max_concurrent_requests': 96, 'api_request_deadline_ms': 12000, 'tracing': True, 'read_quorum': 2, 'write_quorum': 2, 'metrics_interval_s': 15, 'scanner_delay_ms': 500}, 'root_cause': 'unbounded request concurrency', 'fixed_files': {'output/minio_config.json': '{\n  "cache_drives": 2,\n  "max_concurrent_requests": 96,\n  "api_request_deadline_ms": 12000,\n  "tracing": true,\n  "read_quorum": 2,\n  "write_quorum": 2,\n  "metrics_interval_s": 15,\n  "scanner_delay_ms": 500\n}'}, 'output_files': {'output/diagnosis.json': {'status': 'fixed', 'root_cause': 'unbounded request concurrency caused IO queue saturation', 'verification': 'local latency budget restored', 'secondary_fixes': ['restore erasure quorum', 'tighten metrics interval', 'throttle scanner']}, 'output/tuning_plan.json': {'slo_target_p95_ms': 140, 'expected_queue_depth': 8, 'rollback_trigger': 'p95_io_latency_ms > 180 for 10m'}}}
MANIFEST = {'task_id': 'infra/runtime_config_dependency_repair__test__end_to_end__minio__io-latency', 'kind': 'config_json', 'title': 'Repair compact MinIO runtime latency config', 'params': {}, 'expected_outputs': ['output/minio_config.json', 'output/diagnosis.json', 'output/tuning_plan.json']}


def main() -> None:
    data_dir = ROOT / "environment" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    
    for rel, content in VISIBLE_FILES.items():
        path = data_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    
    (data_dir / "task_manifest.json").write_text(
        json.dumps(MANIFEST, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    
    (ROOT / "tests/.ground_truth_distilled.json").write_text(
        json.dumps(GROUND_TRUTH, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    
    
    for stale in [ROOT / "output", ROOT / "validation_result.json"]:
        if stale.is_dir():
            shutil.rmtree(stale)
        elif stale.exists():
            stale.unlink()
    
    print(f"Prepared distilled fixture {MANIFEST['task_id']} ({MANIFEST['kind']}).")


if __name__ == "__main__":
    main()
