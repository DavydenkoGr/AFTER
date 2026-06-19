#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VISIBLE_FILES = {'repo/benchmark-site.conf': 'server {\n    listen 8080;\n    location / {\n        proxy_pass http://app:8000;\n    }\n}\n', 'repo/traffic_profile.json': '{\n  "peak_rps": 180,\n  "expected_request_id_header": "X-Request-Id",\n  "max_connections_per_ip": 20,\n  "health_path": "/healthz"\n}'}
GROUND_TRUTH = {'required_snippets': ['map $http_x_request_id $benchmark_request_id', 'limit_conn_zone $binary_remote_addr zone=benchmark_conn:10m', '"request_id":"$benchmark_request_id"', 'add_header X-Request-Id $benchmark_request_id always', 'limit_conn benchmark_conn 20', 'location = /healthz'], 'fixed_files': {'output/benchmark-site.conf': 'limit_req_zone $binary_remote_addr zone=benchmark:10m rate=5r/s;\nlimit_conn_zone $binary_remote_addr zone=benchmark_conn:10m;\nmap $http_x_request_id $benchmark_request_id {\n    default $http_x_request_id;\n    "" $request_id;\n}\nlog_format benchmark_json escape=json \'{"request_id":"$benchmark_request_id","method":"$request_method","uri":"$request_uri","status":$status,"request_time":$request_time,"upstream_response_time":"$upstream_response_time"}\';\n\nserver {\n    listen 8080;\n    access_log /var/log/nginx/benchmark-access.log benchmark_json;\n    error_page 404 /404.html;\n\n    location = /healthz {\n        access_log off;\n        return 200 \"ok\";\n    }\n\n    location / {\n        add_header X-Request-Id $benchmark_request_id always;\n        limit_req zone=benchmark burst=10 nodelay;\n        limit_conn benchmark_conn 20;\n        proxy_pass http://app:8000;\n    }\n\n    location = /404.html {\n        internal;\n        default_type text/html;\n        return 404 \'<h1>Not found</h1>\';\n    }\n}\n'}, 'report': {'status': 'patched', 'config': 'benchmark-site.conf'}, 'routing_audit': {'health_path': '/healthz', 'request_id_header': 'X-Request-Id', 'max_connections_per_ip': 20, 'peak_rps': 180}}
MANIFEST = {'task_id': 'infra/runtime_config_dependency_repair__val__nginx-request-logging', 'kind': 'nginx_config', 'title': 'Configure Nginx request logging and rate limits', 'params': {}, 'expected_outputs': ['output/benchmark-site.conf', 'output/validation_result.json', 'output/routing_audit.json']}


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
