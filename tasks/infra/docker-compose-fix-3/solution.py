"""INFRA-E2: Fix Docker Compose configuration for ML stack."""
import json
from pathlib import Path

import yaml

# Read the broken docker-compose.yml
broken_compose_path = Path("../environment/data/docker-compose.yml")
with open(broken_compose_path) as f:
    compose_data = yaml.safe_load(f)

issues = []

# Fix 1: Port conflict - jupyter and mlflow both use host port 8080
# Change mlflow from 8080:5000 to 5000:5000
if compose_data["services"]["mlflow"]["ports"][0] == "8080:5000":
    compose_data["services"]["mlflow"]["ports"][0] = "5000:5000"
    issues.append({
        "service": "mlflow",
        "problem": "Port conflict: both jupyter and mlflow map to host port 8080",
        "fix": "Changed mlflow host port from 8080 to 5000"
    })

# Fix 2: Missing healthcheck for postgres
if "healthcheck" not in compose_data["services"]["postgres"]:
    compose_data["services"]["postgres"]["healthcheck"] = {
        "test": ["CMD-SHELL", "pg_isready -U mlflow"],
        "interval": "10s",
        "timeout": "5s",
        "retries": 5
    }
    issues.append({
        "service": "postgres",
        "problem": "Missing healthcheck: mlflow depends_on postgres with condition service_healthy, but postgres has no healthcheck",
        "fix": "Added healthcheck with pg_isready command to postgres service"
    })

# Fix 3: Volume mount syntax error in mlflow
for i, vol in enumerate(compose_data["services"]["mlflow"]["volumes"]):
    if isinstance(vol, str) and vol.startswith("./mlflow-artifacts/") and ":" not in vol:
        compose_data["services"]["mlflow"]["volumes"][i] = "./mlflow-artifacts:/opt/mlflow/artifacts"
        issues.append({
            "service": "mlflow",
            "problem": "Volume mount syntax error: './mlflow-artifacts/opt/mlflow/artifacts' is missing colon separator",
            "fix": "Changed to './mlflow-artifacts:/opt/mlflow/artifacts' with colon between host and container paths"
        })
        break

# Fix 4: Missing restart policy for redis
if "restart" not in compose_data["services"]["redis"]:
    compose_data["services"]["redis"]["restart"] = "unless-stopped"
    issues.append({
        "service": "redis",
        "problem": "Missing restart policy: redis should have restart: unless-stopped",
        "fix": "Added 'restart: unless-stopped' to redis service"
    })

# Write fixed docker-compose.yml
with open("docker-compose-fixed.yml", "w") as f:
    yaml.dump(compose_data, f, default_flow_style=False, sort_keys=False)

# Write diagnosis.json
diagnosis = {
    "n_issues": len(issues),
    "issues": issues
}

with open("diagnosis.json", "w") as f:
    json.dump(diagnosis, f, indent=2)

print(f"Fixed {len(issues)} issues in docker-compose.yml")
