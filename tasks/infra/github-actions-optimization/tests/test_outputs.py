import json
from pathlib import Path

import yaml


def test_optimized_workflow_valid_yaml():
    """optimized_workflow.yml exists and is valid YAML."""
    p = Path("output/optimized_workflow.yml")
    assert p.exists(), "optimized_workflow.yml not found"
    with open(p) as f:
        data = yaml.safe_load(f)
    assert isinstance(data, dict), "YAML root must be a mapping"
    assert "jobs" in data, "YAML missing 'jobs' key"


def test_all_jobs_present():
    """All 8 original jobs are still present."""
    with open("output/optimized_workflow.yml") as f:
        data = yaml.safe_load(f)
    expected_jobs = {
        "lint", "typecheck", "unit-test", "build",
        "setup-db", "integration-test", "security-scan", "deploy-staging",
    }
    actual_jobs = set(data["jobs"].keys())
    missing = expected_jobs - actual_jobs
    assert not missing, f"missing jobs: {missing}"


def test_integration_test_depends_on_build_and_setup_db():
    """integration-test must depend on both build and setup-db."""
    with open("output/optimized_workflow.yml") as f:
        data = yaml.safe_load(f)
    needs = data["jobs"]["integration-test"].get("needs", [])
    if isinstance(needs, str):
        needs = [needs]
    assert "build" in needs, f"integration-test must need 'build', got needs={needs}"
    assert "setup-db" in needs, f"integration-test must need 'setup-db', got needs={needs}"


def test_independent_jobs_not_chained():
    """lint, typecheck, and security-scan should not depend on each other."""
    with open("output/optimized_workflow.yml") as f:
        data = yaml.safe_load(f)
    independent = ["lint", "typecheck", "security-scan"]
    for job_name in independent:
        needs = data["jobs"][job_name].get("needs", [])
        if isinstance(needs, str):
            needs = [needs]
        # These jobs should not depend on any of the other independent jobs
        for other in independent:
            if other != job_name:
                assert other not in needs, (
                    f"{job_name} should not depend on {other}, got needs={needs}"
                )


def test_optimization_report_speedup():
    """optimization_report.json exists with speedup_pct > 20."""
    p = Path("output/optimization_report.json")
    assert p.exists(), "optimization_report.json not found"
    report = json.loads(p.read_text())
    assert "speedup_pct" in report, "missing 'speedup_pct' in report"
    assert report["speedup_pct"] > 20, (
        f"speedup_pct={report['speedup_pct']} is not > 20"
    )
