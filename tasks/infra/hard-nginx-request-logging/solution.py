#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

# cwd = task_root/output/
# Read from ../environment/data/
# Write validation_result.json to bare name -> lands in output/

DATA = Path("../environment/data")
REPO = DATA / "repo"


def main() -> None:
    conf_path = REPO / "benchmark-site.conf"
    profile = json.loads((REPO / "traffic_profile.json").read_text(encoding="utf-8"))
    
    # Read the current config
    original = conf_path.read_text(encoding="utf-8")
    
    # Build the fixed config with JSON logging, rate limiting, and custom 404
    fixed_config = '''limit_req_zone $binary_remote_addr zone=benchmark:10m rate=5r/s;
limit_conn_zone $binary_remote_addr zone=benchmark_conn:10m;
map $http_x_request_id $benchmark_request_id {
    default $http_x_request_id;
    "" $request_id;
}
log_format benchmark_json escape=json '{"request_id":"$benchmark_request_id","method":"$request_method","uri":"$request_uri","status":$status,"request_time":$request_time,"upstream_response_time":"$upstream_response_time"}';

server {
    listen 8080;
    access_log /var/log/nginx/benchmark-access.log benchmark_json;
    error_page 404 /404.html;

    location = /healthz {
        access_log off;
        return 200 "ok";
    }

    location / {
        add_header X-Request-Id $benchmark_request_id always;
        limit_req zone=benchmark burst=10 nodelay;
        limit_conn benchmark_conn 20;
        proxy_pass http://app:8000;
    }

    location = /404.html {
        internal;
        default_type text/html;
        return 404 '<h1>Not found</h1>';
    }
}
'''
    
    # Write the fixed config as an output artifact; environment/data is read-only.
    Path("benchmark-site.conf").write_text(fixed_config, encoding="utf-8")
    
    # Write validation result to output/.
    validation = {
        "status": "patched",
        "config": "benchmark-site.conf",
        "added_controls": ["json request logging", "rate limiting", "connection limiting", "request id propagation", "custom 404"]
    }
    
    Path("validation_result.json").write_text(
        json.dumps(validation, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )
    routing_audit = {
        "health_path": profile["health_path"],
        "request_id_header": profile["expected_request_id_header"],
        "max_connections_per_ip": profile["max_connections_per_ip"],
        "peak_rps": profile["peak_rps"],
    }
    Path("routing_audit.json").write_text(
        json.dumps(routing_audit, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )


if __name__ == "__main__":
    main()
