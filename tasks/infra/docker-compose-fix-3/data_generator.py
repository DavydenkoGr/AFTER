"""INFRA-E2: Generate a broken docker-compose.yml for ML stack."""
import json
from pathlib import Path

OUT = Path("environment/data")
OUT.mkdir(parents=True, exist_ok=True)

# --- Broken docker-compose.yml ---
# Bug 1: jupyter and mlflow both map to host port 8080
# Bug 2: postgres has no healthcheck, but mlflow depends_on postgres with condition: service_healthy
# Bug 3: mlflow artifacts volume missing colon — "./mlflow-artifacts/opt/mlflow/artifacts"
# Bug 4: redis missing restart: unless-stopped (referenced in comment)
broken_compose = """\
version: "3.8"

services:
  jupyter:
    image: jupyter/scipy-notebook:latest
    container_name: ml-jupyter
    ports:
      - "8080:8888"
    environment:
      JUPYTER_ENABLE_LAB: "yes"
      MLFLOW_TRACKING_URI: "http://mlflow:5000"
    volumes:
      - ./notebooks:/workspace/notebooks
      - shared-data:/data
    depends_on:
      - mlflow
    restart: unless-stopped

  mlflow:
    image: ghcr.io/mlflow/mlflow:v2.9.2
    container_name: ml-mlflow
    ports:
      - "8080:5000"
    environment:
      MLFLOW_BACKEND_STORE_URI: "postgresql://mlflow:mlflow@postgres:5432/mlflow"
      MLFLOW_DEFAULT_ARTIFACT_ROOT: "/opt/mlflow/artifacts"
    volumes:
      - "./mlflow-artifacts/opt/mlflow/artifacts"
      - mlflow-db:/mlflow/db
    depends_on:
      postgres:
        condition: service_healthy
    command: >
      mlflow server
      --host 0.0.0.0
      --port 5000
      --backend-store-uri postgresql://mlflow:mlflow@postgres:5432/mlflow
      --default-artifact-root /opt/mlflow/artifacts
    restart: unless-stopped

  postgres:
    image: postgres:15-alpine
    container_name: ml-postgres
    environment:
      POSTGRES_USER: mlflow
      POSTGRES_PASSWORD: mlflow
      POSTGRES_DB: mlflow
    volumes:
      - postgres-data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    restart: unless-stopped

  # TODO: add restart: unless-stopped policy
  redis:
    image: redis:7-alpine
    container_name: ml-redis
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data
    command: redis-server --appendonly yes

volumes:
  shared-data:
  mlflow-db:
  postgres-data:
  redis-data:
"""

(OUT / "docker-compose.yml").write_text(broken_compose)

# --- Ground truth ---
ground_truth = {
    "n_issues": 4,
    "issues": [
        {
            "service": "mlflow",
            "problem": "Port conflict: both jupyter and mlflow map to host port 8080",
            "fix": "Change mlflow host port from 8080 to 5000 (or another free port)"
        },
        {
            "service": "postgres",
            "problem": "Missing healthcheck: mlflow depends_on postgres with condition service_healthy, but postgres has no healthcheck",
            "fix": "Add healthcheck with pg_isready command to postgres service"
        },
        {
            "service": "mlflow",
            "problem": "Volume mount syntax error: './mlflow-artifacts/opt/mlflow/artifacts' is missing colon separator",
            "fix": "Change to './mlflow-artifacts:/opt/mlflow/artifacts' with colon between host and container paths"
        },
        {
            "service": "redis",
            "problem": "Missing restart policy: redis should have restart: unless-stopped",
            "fix": "Add 'restart: unless-stopped' to redis service"
        }
    ]
}

Path("tests").mkdir(parents=True, exist_ok=True)
Path("tests/.ground_truth_issues.json").write_text(json.dumps(ground_truth, indent=2))

print(f"INFRA-E2: generated broken docker-compose.yml in {OUT}")
print(f"INFRA-E2: ground truth saved to {Path('tests/.ground_truth_issues.json')}")
