"""INFRA-H2: Terraform + Monitoring Migration Solution.

Reads:
  - ../environment/data/deploy.sh
  - ../environment/data/monitoring_notes.md

Writes (bare paths, cwd=output/):
  - main.tf
  - alerts.yml
  - dashboard.json
  - migration_report.json
"""
import json
import re
from pathlib import Path

# Read inputs from ../environment/data/
deploy_script = Path("../environment/data/deploy.sh").read_text()
monitoring_notes = Path("../environment/data/monitoring_notes.md").read_text()
security_requirements = Path("../environment/data/security_requirements.md").read_text()
cost_constraints = json.loads(Path("../environment/data/cost_constraints.json").read_text())

# --- Parse deploy.sh for resources ---

# Extract project, region, zones, network name, bucket name
project_id = re.search(r'PROJECT_ID="([^"]+)"', deploy_script).group(1)
region = re.search(r'REGION="([^"]+)"', deploy_script).group(1)
zone_a = re.search(r'ZONE_A="([^"]+)"', deploy_script).group(1)
zone_b = re.search(r'ZONE_B="([^"]+)"', deploy_script).group(1)
network_name = re.search(r'NETWORK_NAME="([^"]+)"', deploy_script).group(1)
bucket_name = re.search(r'BUCKET_NAME="([^"]+)"', deploy_script).group(1)

# Build Terraform JSON
tf_config = {
    "resource": {
        "google_compute_network": {
            "ml_platform_vpc": {
                "name": network_name,
                "project": project_id,
                "auto_create_subnetworks": False,
                "routing_mode": "REGIONAL"
            }
        },
        "google_compute_subnetwork": {
            "web_subnet": {
                "name": "web-subnet",
                "project": project_id,
                "network": network_name,
                "region": region,
                "ip_cidr_range": "10.0.1.0/24"
            },
            "backend_subnet": {
                "name": "backend-subnet",
                "project": project_id,
                "network": network_name,
                "region": region,
                "ip_cidr_range": "10.0.2.0/24"
            }
        },
        "google_compute_firewall": {
            "allow_http": {
                "name": "allow-http",
                "project": project_id,
                "network": network_name,
                "direction": "INGRESS",
                "allow": [
                    {"protocol": "tcp", "ports": ["80", "443"]}
                ],
                "source_ranges": ["0.0.0.0/0"],
                "target_tags": ["web-server"]
            },
            "allow_internal": {
                "name": "allow-internal",
                "project": project_id,
                "network": network_name,
                "direction": "INGRESS",
                "allow": [
                    {"protocol": "tcp", "ports": ["0-65535"]},
                    {"protocol": "udp", "ports": ["0-65535"]},
                    {"protocol": "icmp"}
                ],
                "source_ranges": ["10.0.0.0/16"]
            },
            "allow_health_check": {
                "name": "allow-health-check",
                "project": project_id,
                "network": network_name,
                "direction": "INGRESS",
                "allow": [
                    {"protocol": "tcp", "ports": ["8080"]}
                ],
                "source_ranges": ["130.211.0.0/22", "35.191.0.0/16"],
                "target_tags": ["web-server", "api-server"]
            }
        },
        "google_compute_instance": {
            "web_server_1": {
                "name": "web-server-1",
                "project": project_id,
                "zone": zone_a,
                "machine_type": "e2-standard-2",
                "tags": ["web-server"],
                "labels": cost_constraints["required_labels"],
                "service_account": {
                    "email": "ml-platform-runtime@ml-platform-prod.iam.gserviceaccount.com",
                    "scopes": [cost_constraints["service_account_scope"]]
                },
                "boot_disk": {
                    "initialize_params": {
                        "image": "ubuntu-os-cloud/ubuntu-2204-lts",
                        "size": 50
                    }
                },
                "network_interface": {
                    "subnetwork": "web-subnet"
                },
                "metadata": {
                    "startup-script": "#!/bin/bash\napt-get update && apt-get install -y nginx\nsystemctl enable nginx"
                }
            },
            "api_server_1": {
                "name": "api-server-1",
                "project": project_id,
                "zone": zone_a,
                "machine_type": "n1-standard-4",
                "tags": ["api-server"],
                "labels": cost_constraints["required_labels"],
                "service_account": {
                    "email": "ml-platform-runtime@ml-platform-prod.iam.gserviceaccount.com",
                    "scopes": [cost_constraints["service_account_scope"]]
                },
                "boot_disk": {
                    "initialize_params": {
                        "image": "ubuntu-os-cloud/ubuntu-2204-lts",
                        "size": 100
                    }
                },
                "network_interface": {
                    "subnetwork": "backend-subnet"
                },
                "guest_accelerator": [
                    {
                        "type": "nvidia-tesla-t4",
                        "count": 1
                    }
                ],
                "metadata": {
                    "startup-script": "#!/bin/bash\napt-get update && apt-get install -y docker.io nvidia-container-toolkit\ndocker pull registry.example.com/ml-api:latest\ndocker run -d -p 8080:8080 registry.example.com/ml-api:latest"
                }
            },
            "worker_1": {
                "name": "worker-1",
                "project": project_id,
                "zone": zone_b,
                "machine_type": "e2-standard-4",
                "tags": ["worker"],
                "labels": cost_constraints["required_labels"],
                "service_account": {
                    "email": "ml-platform-runtime@ml-platform-prod.iam.gserviceaccount.com",
                    "scopes": [cost_constraints["service_account_scope"]]
                },
                "boot_disk": {
                    "initialize_params": {
                        "image": "ubuntu-os-cloud/ubuntu-2204-lts",
                        "size": 200
                    }
                },
                "network_interface": {
                    "subnetwork": "backend-subnet"
                },
                "metadata": {
                    "startup-script": "#!/bin/bash\napt-get update && apt-get install -y docker.io\ndocker pull registry.example.com/ml-worker:latest\ndocker run -d registry.example.com/ml-worker:latest"
                }
            }
        },
        "google_storage_bucket": {
            "ml_platform_artifacts": {
                "name": bucket_name,
                "project": project_id,
                "location": region,
                "uniform_bucket_level_access": cost_constraints["bucket_uniform_access"],
                "versioning": {
                    "enabled": True
                }
            }
        }
    }
}

# Write main.tf (bare path)
Path("main.tf").write_text(json.dumps(tf_config, indent=2))

# --- Create alerts.yml ---
alerts = {
    "groups": [
        {
            "name": "infrastructure",
            "rules": [
                {
                    "alert": "APILatencyHigh",
                    "expr": 'histogram_quantile(0.95, rate(ml_api_request_duration_seconds_bucket[5m])) > 0.5',
                    "for": "5m",
                    "labels": {"severity": "critical"},
                    "annotations": {
                        "summary": "API p95 latency exceeds 500ms"
                    }
                },
                {
                    "alert": "DiskUsageHigh",
                    "expr": '(node_filesystem_avail_bytes / node_filesystem_size_bytes) < 0.2',
                    "for": "5m",
                    "labels": {"severity": "warning"},
                    "annotations": {
                        "summary": "Disk usage exceeds 80%"
                    }
                },
                {
                    "alert": "InstanceDown",
                    "expr": 'up{job="node"} == 0',
                    "for": "5m",
                    "labels": {"severity": "critical"},
                    "annotations": {
                        "summary": "Compute instance is unreachable"
                    }
                },
                {
                    "alert": "ErrorRateHigh",
                    "expr": '(rate(ml_api_requests_total{status_code=~"5.."}[5m]) / rate(ml_api_requests_total[5m])) > 0.05',
                    "for": "5m",
                    "labels": {"severity": "critical"},
                    "annotations": {
                        "summary": "HTTP 5xx error rate exceeds 5%"
                    }
                },
                {
                    "alert": "GPUMemoryHigh",
                    "expr": '(ml_api_gpu_memory_bytes / 17179869184) > 0.9',
                    "for": "5m",
                    "labels": {"severity": "warning"},
                    "annotations": {
                        "summary": "GPU memory usage exceeds 90% on API server"
                    }
                }
            ]
        }
    ]
}

import yaml
Path("alerts.yml").write_text(yaml.dump(alerts, default_flow_style=False))

# --- Create dashboard.json ---
dashboard = {
    "title": "Infrastructure Dashboard",
    "panels": [
        {
            "title": "CPU Usage",
            "type": "graph",
            "targets": [{"expr": 'rate(node_cpu_seconds_total{mode!="idle"}[5m])'}]
        },
        {
            "title": "Memory Usage",
            "type": "graph",
            "targets": [{"expr": '1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)'}]
        },
        {
            "title": "API Latency",
            "type": "graph",
            "targets": [
                {"expr": 'histogram_quantile(0.50, rate(ml_api_request_duration_seconds_bucket[5m]))'},
                {"expr": 'histogram_quantile(0.95, rate(ml_api_request_duration_seconds_bucket[5m]))'},
                {"expr": 'histogram_quantile(0.99, rate(ml_api_request_duration_seconds_bucket[5m]))'}
            ]
        },
        {
            "title": "Error Rate",
            "type": "graph",
            "targets": [{"expr": 'rate(ml_api_requests_total{status_code=~"5.."}[5m]) / rate(ml_api_requests_total[5m])'}]
        },
        {
            "title": "GPU Utilization",
            "type": "graph",
            "targets": [{"expr": 'ml_api_gpu_memory_bytes / 17179869184'}]
        },
        {
            "title": "Disk Usage",
            "type": "graph",
            "targets": [{"expr": '1 - (node_filesystem_avail_bytes / node_filesystem_size_bytes)'}]
        }
    ]
}

Path("dashboard.json").write_text(json.dumps(dashboard, indent=2))

# --- Create migration_report.json ---
report = {
    "resources_extracted": 10,
    "alerts_created": 5,
    "dashboard_panels": 6,
    "manual_steps": [
        "Enable Compute Engine API and Storage API in GCP project",
        "Configure service account with appropriate IAM roles",
        "Install GPU drivers on api-server-1 after instance creation",
        "Configure Docker registry credentials on instances",
        "Set up Prometheus scrape configs for node_exporter and API /metrics endpoint",
        "Import Grafana dashboard JSON via UI or provisioning"
    ]
}

Path("migration_report.json").write_text(json.dumps(report, indent=2))

policy_report = {
    "required_labels": cost_constraints["required_labels"],
    "service_account_scope": cost_constraints["service_account_scope"],
    "bucket_uniform_access": cost_constraints["bucket_uniform_access"],
    "security_requirements_applied": [
        "compute labels",
        "dedicated runtime service account",
        "bucket uniform access",
        "no public ssh ingress",
    ],
    "manual_policy_review": [
        "verify service account exists before terraform apply",
        "confirm IAM bindings are approved by platform security",
    ],
}
Path("policy_report.json").write_text(json.dumps(policy_report, indent=2))

print("Migration complete: main.tf, alerts.yml, dashboard.json, migration_report.json created")
