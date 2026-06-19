"""INFRA-H2: Generate deploy script and monitoring notes for migration task."""
import json
import textwrap
from pathlib import Path

SEED = 42  # deterministic (no randomness needed for this task)

OUT = Path("environment/data")
OUT.mkdir(parents=True, exist_ok=True)

# --- Deploy script (~100 lines) ---
(OUT / "deploy.sh").write_text(textwrap.dedent("""\
    #!/bin/bash
    # deploy.sh — Manual cloud infrastructure deployment script
    # WARNING: This script is fragile. Migrate to Terraform ASAP.
    set -euo pipefail

    PROJECT_ID="ml-platform-prod"
    REGION="us-central1"
    ZONE_A="us-central1-a"
    ZONE_B="us-central1-b"
    NETWORK_NAME="ml-platform-vpc"
    BUCKET_NAME="ml-platform-artifacts-prod"

    echo "=== Creating VPC Network ==="
    gcloud compute networks create $NETWORK_NAME \\
        --project=$PROJECT_ID \\
        --subnet-mode=custom \\
        --bgp-routing-mode=regional

    echo "=== Creating Subnets ==="
    gcloud compute networks subnets create web-subnet \\
        --project=$PROJECT_ID \\
        --network=$NETWORK_NAME \\
        --region=$REGION \\
        --range=10.0.1.0/24

    gcloud compute networks subnets create backend-subnet \\
        --project=$PROJECT_ID \\
        --network=$NETWORK_NAME \\
        --region=$REGION \\
        --range=10.0.2.0/24

    echo "=== Creating Firewall Rules ==="
    # Allow HTTP/HTTPS from internet to web instances
    gcloud compute firewall-rules create allow-http \\
        --project=$PROJECT_ID \\
        --network=$NETWORK_NAME \\
        --direction=INGRESS \\
        --action=ALLOW \\
        --rules=tcp:80,tcp:443 \\
        --source-ranges=0.0.0.0/0 \\
        --target-tags=web-server

    # Allow internal communication between all instances
    gcloud compute firewall-rules create allow-internal \\
        --project=$PROJECT_ID \\
        --network=$NETWORK_NAME \\
        --direction=INGRESS \\
        --action=ALLOW \\
        --rules=tcp:0-65535,udp:0-65535,icmp \\
        --source-ranges=10.0.0.0/16

    # Allow health check probes from GCP ranges
    gcloud compute firewall-rules create allow-health-check \\
        --project=$PROJECT_ID \\
        --network=$NETWORK_NAME \\
        --direction=INGRESS \\
        --action=ALLOW \\
        --rules=tcp:8080 \\
        --source-ranges=130.211.0.0/22,35.191.0.0/16 \\
        --target-tags=web-server,api-server

    echo "=== Creating Compute Instances ==="
    # Web server — serves frontend, handles TLS termination
    gcloud compute instances create web-server-1 \\
        --project=$PROJECT_ID \\
        --zone=$ZONE_A \\
        --machine-type=e2-standard-2 \\
        --subnet=web-subnet \\
        --tags=web-server \\
        --image-family=ubuntu-2204-lts \\
        --image-project=ubuntu-os-cloud \\
        --boot-disk-size=50GB \\
        --metadata=startup-script='#!/bin/bash
    apt-get update && apt-get install -y nginx
    systemctl enable nginx'

    # API server — ML inference endpoint
    gcloud compute instances create api-server-1 \\
        --project=$PROJECT_ID \\
        --zone=$ZONE_A \\
        --machine-type=n1-standard-4 \\
        --subnet=backend-subnet \\
        --tags=api-server \\
        --image-family=ubuntu-2204-lts \\
        --image-project=ubuntu-os-cloud \\
        --boot-disk-size=100GB \\
        --accelerator=type=nvidia-tesla-t4,count=1 \\
        --metadata=startup-script='#!/bin/bash
    apt-get update && apt-get install -y docker.io nvidia-container-toolkit
    docker pull registry.example.com/ml-api:latest
    docker run -d -p 8080:8080 registry.example.com/ml-api:latest'

    # Worker — async batch processing
    gcloud compute instances create worker-1 \\
        --project=$PROJECT_ID \\
        --zone=$ZONE_B \\
        --machine-type=e2-standard-4 \\
        --subnet=backend-subnet \\
        --tags=worker \\
        --image-family=ubuntu-2204-lts \\
        --image-project=ubuntu-os-cloud \\
        --boot-disk-size=200GB \\
        --metadata=startup-script='#!/bin/bash
    apt-get update && apt-get install -y docker.io
    docker pull registry.example.com/ml-worker:latest
    docker run -d registry.example.com/ml-worker:latest'

    echo "=== Creating Storage Bucket ==="
    gsutil mb -p $PROJECT_ID -l $REGION -b on gs://$BUCKET_NAME/
    gsutil versioning set on gs://$BUCKET_NAME/

    echo "=== Deployment Complete ==="
    echo "Web:    $(gcloud compute instances describe web-server-1 --zone=$ZONE_A --format='get(networkInterfaces[0].accessConfigs[0].natIP)')"
    echo "API:    $(gcloud compute instances describe api-server-1 --zone=$ZONE_A --format='get(networkInterfaces[0].networkIP)')"
    echo "Worker: $(gcloud compute instances describe worker-1 --zone=$ZONE_B --format='get(networkInterfaces[0].networkIP)')"
"""))

# --- Monitoring notes ---
(OUT / "monitoring_notes.md").write_text(textwrap.dedent("""\
    # Monitoring Requirements — ML Platform

    ## Alerts needed

    1. **API Latency** — alert if p95 latency of the API server exceeds 500ms
       for more than 5 minutes. This usually means the model is overloaded.

    2. **Disk Usage** — alert if disk usage on any instance exceeds 80%.
       The worker fills up disk with temp files from batch processing.

    3. **Instance Down** — alert if any compute instance is unreachable
       for more than 5 minutes. We've had outages where the worker died
       silently and nobody noticed for hours.

    4. **Error Rate** — alert if HTTP 5xx error rate on the API server
       exceeds 5% of total requests. Usually means OOM or model crash.

    5. **GPU Memory** — alert if GPU memory usage on API server exceeds 90%.
       The T4 has 16GB and our model uses ~12GB, leaves little headroom.

    ## Dashboard

    The dashboard should show at minimum:
    - CPU usage per instance
    - Memory usage per instance
    - API request latency (p50, p95, p99)
    - Error rate (5xx / total)
    - GPU utilization and memory (for api-server)
    - Disk usage per instance

    ## Notes
    - We use Prometheus + Grafana stack
    - node_exporter runs on all instances
    - API server exposes /metrics endpoint with custom metrics:
      - `ml_api_request_duration_seconds` (histogram)
      - `ml_api_requests_total` (counter, label: status_code)
      - `ml_api_gpu_memory_bytes` (gauge)
"""))

(OUT / "security_requirements.md").write_text(textwrap.dedent("""\
    # Security and Operations Requirements

    - All compute instances must carry labels: env=prod, owner=ml-platform.
    - All compute instances must use a dedicated service account with cloud-platform scope.
    - Storage buckets must enable versioning and uniform bucket-level access.
    - Terraform output should document manual IAM/API/registry/Grafana steps that remain outside IaC.
    - Public ingress should be limited to HTTP/HTTPS only; SSH must not be opened to 0.0.0.0/0.
"""))

(OUT / "cost_constraints.json").write_text(json.dumps({
    "required_labels": {"env": "prod", "owner": "ml-platform"},
    "max_public_firewall_ports": ["80", "443"],
    "bucket_uniform_access": True,
    "service_account_scope": "https://www.googleapis.com/auth/cloud-platform"
}, indent=2))

# --- Ground truth ---
ground_truth = {
    "resources": {
        "compute_instances": 3,
        "networks": 1,
        "subnets": 2,
        "firewall_rules": 3,
        "storage_buckets": 1,
        "total": 10,
    },
    "alerts": [
        "api_latency_high",
        "disk_usage_high",
        "instance_down",
        "error_rate_high",
        "gpu_memory_high",
    ],
    "dashboard_panels": [
        "cpu_usage",
        "memory_usage",
        "api_latency",
        "error_rate",
        "gpu_utilization",
        "disk_usage",
    ],
    "required_labels": {"env": "prod", "owner": "ml-platform"},
    "service_account_scope": "https://www.googleapis.com/auth/cloud-platform",
    "bucket_uniform_access": True,
}

Path("tests/.ground_truth_migration.json").write_text(json.dumps(ground_truth, indent=2))

print(f"INFRA-H2: generated deploy.sh and monitoring_notes.md in {OUT}")
print(f"INFRA-H2: ground truth saved to .ground_truth_migration.json")
