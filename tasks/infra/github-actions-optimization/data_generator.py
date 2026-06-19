"""INFRA-M2: Generate GitHub Actions workflow and timing log for CI optimization."""
import json
import yaml
from pathlib import Path

# No randomness needed — deterministic file generation
OUT = Path("environment/data")
OUT.mkdir(parents=True, exist_ok=True)

# --- 1. GitHub Actions workflow with 8 sequential jobs ---
workflow = {
    "name": "CI Pipeline",
    "on": {
        "push": {"branches": ["main"]},
        "pull_request": {"branches": ["main"]},
    },
    "jobs": {
        "lint": {
            "runs-on": "ubuntu-latest",
            "steps": [
                {"uses": "actions/checkout@v4"},
                {"name": "Install dependencies", "run": "pip install ruff"},
                {"name": "Run linter", "run": "ruff check src/"},
            ],
        },
        "typecheck": {
            "runs-on": "ubuntu-latest",
            "needs": ["lint"],
            "steps": [
                {"uses": "actions/checkout@v4"},
                {"name": "Install dependencies", "run": "pip install mypy types-requests"},
                {"name": "Run type checker", "run": "mypy src/ --ignore-missing-imports"},
            ],
        },
        "unit-test": {
            "runs-on": "ubuntu-latest",
            "needs": ["typecheck"],
            "steps": [
                {"uses": "actions/checkout@v4"},
                {"name": "Install dependencies", "run": "pip install -r requirements.txt && pip install pytest pytest-cov"},
                {"name": "Run unit tests", "run": "pytest tests/unit/ --cov=src --cov-report=xml"},
                {
                    "name": "Upload coverage",
                    "uses": "actions/upload-artifact@v4",
                    "with": {"name": "coverage-report", "path": "coverage.xml"},
                },
            ],
        },
        "build": {
            "runs-on": "ubuntu-latest",
            "needs": ["unit-test"],
            "outputs": {
                "artifact_path": "${{ steps.build_step.outputs.artifact_path }}",
            },
            "steps": [
                {"uses": "actions/checkout@v4"},
                {"name": "Install dependencies", "run": "pip install -r requirements.txt && pip install build"},
                {
                    "name": "Build package",
                    "id": "build_step",
                    "run": (
                        "python -m build\n"
                        'echo "artifact_path=dist/" >> $GITHUB_OUTPUT'
                    ),
                },
                {
                    "name": "Upload build artifact",
                    "uses": "actions/upload-artifact@v4",
                    "with": {"name": "build-artifact", "path": "dist/"},
                },
            ],
        },
        "setup-db": {
            "runs-on": "ubuntu-latest",
            "needs": ["build"],
            "services": {
                "postgres": {
                    "image": "postgres:15",
                    "env": {
                        "POSTGRES_USER": "test",
                        "POSTGRES_PASSWORD": "test",
                        "POSTGRES_DB": "testdb",
                    },
                    "ports": ["5432:5432"],
                    "options": "--health-cmd pg_isready --health-interval 10s --health-timeout 5s --health-retries 5",
                },
            },
            "steps": [
                {"uses": "actions/checkout@v4"},
                {"name": "Install dependencies", "run": "pip install -r requirements.txt && pip install alembic psycopg2-binary"},
                {"name": "Run migrations", "run": "alembic upgrade head"},
                {
                    "name": "Upload migration state",
                    "uses": "actions/upload-artifact@v4",
                    "with": {"name": "migration-state", "path": "alembic/versions/"},
                },
            ],
        },
        "integration-test": {
            "runs-on": "ubuntu-latest",
            "needs": ["setup-db"],
            "services": {
                "postgres": {
                    "image": "postgres:15",
                    "env": {
                        "POSTGRES_USER": "test",
                        "POSTGRES_PASSWORD": "test",
                        "POSTGRES_DB": "testdb",
                    },
                    "ports": ["5432:5432"],
                    "options": "--health-cmd pg_isready --health-interval 10s --health-timeout 5s --health-retries 5",
                },
            },
            "steps": [
                {"uses": "actions/checkout@v4"},
                {
                    "name": "Download build artifact",
                    "uses": "actions/download-artifact@v4",
                    "with": {"name": "build-artifact", "path": "dist/"},
                },
                {
                    "name": "Download migration state",
                    "uses": "actions/download-artifact@v4",
                    "with": {"name": "migration-state", "path": "alembic/versions/"},
                },
                {"name": "Install dependencies", "run": "pip install -r requirements.txt && pip install pytest psycopg2-binary"},
                {
                    "name": "Install built package",
                    "run": "pip install dist/*.whl",
                },
                {
                    "name": "Run migrations",
                    "run": "alembic upgrade head",
                },
                {
                    "name": "Run integration tests",
                    "run": "pytest tests/integration/ -v --tb=short",
                },
            ],
        },
        "security-scan": {
            "runs-on": "ubuntu-latest",
            "needs": ["integration-test"],
            "steps": [
                {"uses": "actions/checkout@v4"},
                {"name": "Install dependencies", "run": "pip install bandit safety"},
                {"name": "Run Bandit", "run": "bandit -r src/ -f json -o bandit-report.json || true"},
                {"name": "Run Safety check", "run": "safety check --json > safety-report.json || true"},
                {
                    "name": "Upload security reports",
                    "uses": "actions/upload-artifact@v4",
                    "with": {"name": "security-reports", "path": "*-report.json"},
                },
            ],
        },
        "deploy-staging": {
            "runs-on": "ubuntu-latest",
            "needs": ["security-scan"],
            "steps": [
                {"uses": "actions/checkout@v4"},
                {
                    "name": "Download build artifact",
                    "uses": "actions/download-artifact@v4",
                    "with": {"name": "build-artifact", "path": "dist/"},
                },
                {"name": "Deploy to staging", "run": "echo 'Deploying dist/*.whl to staging...' && ls dist/"},
            ],
        },
    },
}

# Write as YAML
with open(OUT / "workflow.yml", "w") as f:
    yaml.dump(workflow, f, default_flow_style=False, sort_keys=False, allow_unicode=True)

# --- 2. Timing log ---
timing_log = {
    "lint": {"avg_duration_minutes": 2, "p95_duration_minutes": 3},
    "typecheck": {"avg_duration_minutes": 3, "p95_duration_minutes": 4},
    "unit-test": {"avg_duration_minutes": 5, "p95_duration_minutes": 7},
    "build": {"avg_duration_minutes": 4, "p95_duration_minutes": 5},
    "setup-db": {"avg_duration_minutes": 3, "p95_duration_minutes": 4},
    "integration-test": {"avg_duration_minutes": 8, "p95_duration_minutes": 12},
    "security-scan": {"avg_duration_minutes": 3, "p95_duration_minutes": 4},
    "deploy-staging": {"avg_duration_minutes": 2, "p95_duration_minutes": 3},
}

(OUT / "timing_log.json").write_text(json.dumps(timing_log, indent=2))

# --- 3. Ground truth ---
# Correct dependency graph:
# - lint, typecheck, security-scan: no real data deps, can run in parallel
# - unit-test: needs checkout only (no deps on other jobs)
# - build: needs checkout only (no deps on other jobs)
# - setup-db: needs checkout only (no deps on other jobs)
# - integration-test: needs build (artifact) AND setup-db (migration state)
# - deploy-staging: needs build (artifact), and also integration-test should pass first
#
# Optimal parallel layout:
# Stage 1 (parallel): lint(2), typecheck(3), unit-test(5), build(4), setup-db(3), security-scan(3) => 5 min
# Stage 2: integration-test(8) needs build+setup-db => 8 min
# Stage 3: deploy-staging(2) needs build+integration-test => 2 min
# Total: 5 + 8 + 2 = 15 min
# Original: 2+3+5+4+3+8+3+2 = 30 min
# Speedup: (30-15)/30 = 50%

ground_truth = {
    "original_duration_minutes": 30,
    "optimized_duration_minutes": 15,
    "speedup_pct": 50.0,
    "dependency_graph": {
        "lint": [],
        "typecheck": [],
        "unit-test": [],
        "build": [],
        "setup-db": [],
        "integration-test": ["build", "setup-db"],
        "security-scan": [],
        "deploy-staging": ["build", "integration-test"],
    },
    "changes": [
        {"job": "typecheck", "change_type": "parallelized", "description": "Removed dependency on lint — no data dependency"},
        {"job": "unit-test", "change_type": "parallelized", "description": "Removed dependency on typecheck — no data dependency"},
        {"job": "build", "change_type": "parallelized", "description": "Removed dependency on unit-test — no data dependency"},
        {"job": "setup-db", "change_type": "parallelized", "description": "Removed dependency on build — no data dependency, only needs checkout"},
        {"job": "integration-test", "change_type": "parallelized", "description": "Changed needs from [setup-db] to [build, setup-db] — requires artifacts from both"},
        {"job": "security-scan", "change_type": "parallelized", "description": "Removed dependency on integration-test — only needs checkout"},
        {"job": "deploy-staging", "change_type": "parallelized", "description": "Changed needs from [security-scan] to [build, integration-test] — needs build artifact and test pass"},
        {"job": "unit-test", "change_type": "cache_added", "description": "Added pip cache step"},
        {"job": "build", "change_type": "cache_added", "description": "Added pip cache step"},
        {"job": "integration-test", "change_type": "cache_added", "description": "Added pip cache step"},
    ],
}

TASK_ROOT = Path(".")
(TASK_ROOT / "tests/.ground_truth_optimization.json").write_text(json.dumps(ground_truth, indent=2))

print(f"INFRA-M2: generated workflow with 8 jobs -> {OUT / 'workflow.yml'}")
print(f"INFRA-M2: generated timing log -> {OUT / 'timing_log.json'}")
print(f"INFRA-M2: ground truth saved to {TASK_ROOT / 'tests/.ground_truth_optimization.json'}")
