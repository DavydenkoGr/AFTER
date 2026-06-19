"""Tests for INFRA-H1-k8s-troubleshoot: K8s Deployment Troubleshooter."""
import json
import yaml
from pathlib import Path

FIXED = Path("output/fixed_manifests")
MANIFEST_NAMES = ["deployment.yaml", "service.yaml", "configmap.yaml", "ingress.yaml", "hpa.yaml"]


def test_all_fixed_manifests_exist_and_valid_yaml():
    """All 5 fixed manifests exist and are valid YAML."""
    for name in MANIFEST_NAMES:
        p = FIXED / name
        assert p.exists(), f"{name} not found in output/fixed_manifests/"
        data = yaml.safe_load(p.read_text())
        assert isinstance(data, dict), f"{name} is not a valid YAML mapping"


def test_service_selector_matches_deployment_labels():
    """Service selector must match Deployment pod labels."""
    deployment = yaml.safe_load((FIXED / "deployment.yaml").read_text())
    service = yaml.safe_load((FIXED / "service.yaml").read_text())

    deploy_label = deployment["spec"]["template"]["metadata"]["labels"]["app"]
    service_selector = service["spec"]["selector"]["app"]
    assert deploy_label == service_selector, (
        f"Label mismatch: Deployment label 'app: {deploy_label}' "
        f"!= Service selector 'app: {service_selector}'"
    )


def test_container_memory_limit_sufficient():
    """Container memory limit must be at least 512Mi."""
    deployment = yaml.safe_load((FIXED / "deployment.yaml").read_text())
    container = deployment["spec"]["template"]["spec"]["containers"][0]
    mem_limit = container["resources"]["limits"]["memory"]

    # Parse memory value (supports Mi and Gi suffixes)
    if isinstance(mem_limit, str):
        if mem_limit.endswith("Gi"):
            mem_mi = int(mem_limit.replace("Gi", "")) * 1024
        elif mem_limit.endswith("Mi"):
            mem_mi = int(mem_limit.replace("Mi", ""))
        else:
            mem_mi = int(mem_limit) // (1024 * 1024)  # bytes to Mi
    else:
        mem_mi = int(mem_limit) // (1024 * 1024)

    assert mem_mi >= 512, f"Memory limit {mem_limit} ({mem_mi}Mi) is less than 512Mi"


def test_configmap_mount_path_correct():
    """ConfigMap must be mounted at /app/config (where the app reads from)."""
    deployment = yaml.safe_load((FIXED / "deployment.yaml").read_text())
    container = deployment["spec"]["template"]["spec"]["containers"][0]
    volume_mounts = container.get("volumeMounts", [])

    config_mount = None
    for vm in volume_mounts:
        if "config" in vm.get("name", "").lower():
            config_mount = vm
            break

    assert config_mount is not None, "No config volume mount found"
    assert config_mount["mountPath"] == "/app/config", (
        f"ConfigMap mounted at {config_mount['mountPath']}, expected /app/config"
    )


def test_diagnosis_has_five_issues():
    """diagnosis.json must have exactly 5 issues."""
    p = Path("output/diagnosis.json")
    assert p.exists(), "diagnosis.json not found"
    data = json.loads(p.read_text())
    assert "issues" in data, "diagnosis.json must have 'issues' key"
    assert len(data["issues"]) == 5, (
        f"Expected 5 issues, got {len(data['issues'])}"
    )
    assert "dependency_chain" in data, "diagnosis.json must have 'dependency_chain' key"


def test_ingress_pathtype_not_prefix():
    """Ingress regex path must NOT use pathType 'Prefix' (nginx requires ImplementationSpecific)."""
    ingress = yaml.safe_load((FIXED / "ingress.yaml").read_text())
    paths = ingress["spec"]["rules"][0]["http"]["paths"]
    for path_entry in paths:
        path_val = path_entry.get("path", "")
        path_type = path_entry.get("pathType", "")
        # If path contains regex syntax, pathType must not be Prefix
        if "(" in path_val or ")" in path_val or ".*" in path_val:
            assert path_type != "Prefix", (
                f"Ingress path '{path_val}' uses regex but pathType is 'Prefix'. "
                f"nginx-ingress requires 'ImplementationSpecific' for regex paths."
            )


def test_hpa_targets_memory():
    """HPA must target memory metric (not just cpu)."""
    hpa = yaml.safe_load((FIXED / "hpa.yaml").read_text())
    metrics = hpa["spec"]["metrics"]

    metric_names = [m["resource"]["name"] for m in metrics if m.get("type") == "Resource"]
    assert "memory" in metric_names, (
        f"HPA metrics {metric_names} do not include 'memory' — app is memory-bound"
    )
