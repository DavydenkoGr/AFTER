import yaml
import pytest
import pathlib


MANIFESTS_FILE = "output/manifests.yaml"


@pytest.fixture(scope="module")
def docs():
    """Parse all YAML documents from manifests.yaml."""
    content = pathlib.Path(MANIFESTS_FILE).read_text()
    return [d for d in yaml.safe_load_all(content) if d is not None]


@pytest.fixture(scope="module")
def by_kind(docs):
    return {d["kind"]: d for d in docs}


# ── 1. File existence and basic parse ────────────────────────────────────────

def test_manifests_file_exists():
    assert pathlib.Path(MANIFESTS_FILE).exists(), "manifests.yaml not found"


def test_exactly_three_documents(docs):
    assert len(docs) == 3, f"Expected 3 YAML documents, got {len(docs)}"


def test_all_three_kinds_present(by_kind):
    assert "Deployment" in by_kind
    assert "Service" in by_kind
    assert "ConfigMap" in by_kind


# ── 2. Deployment structure ───────────────────────────────────────────────────

def test_deployment_api_version(by_kind):
    dep = by_kind["Deployment"]
    assert dep["apiVersion"] == "apps/v1"


def test_deployment_name(by_kind):
    dep = by_kind["Deployment"]
    assert dep["metadata"]["name"] == "webapi"


def test_deployment_replicas(by_kind):
    dep = by_kind["Deployment"]
    assert dep["spec"]["replicas"] == 3


def test_deployment_selector_matches_pod_labels(by_kind):
    dep = by_kind["Deployment"]
    selector = dep["spec"]["selector"]["matchLabels"]
    pod_labels = dep["spec"]["template"]["metadata"]["labels"]
    assert selector == pod_labels, "matchLabels must equal pod template labels"


def test_deployment_pod_label_app(by_kind):
    dep = by_kind["Deployment"]
    pod_labels = dep["spec"]["template"]["metadata"]["labels"]
    assert pod_labels.get("app") == "webapi"


def test_deployment_container_image(by_kind):
    dep = by_kind["Deployment"]
    container = dep["spec"]["template"]["spec"]["containers"][0]
    assert container["image"] == "registry.example.com/webapi:1.2.3"


def test_deployment_container_port(by_kind):
    dep = by_kind["Deployment"]
    container = dep["spec"]["template"]["spec"]["containers"][0]
    ports = container["ports"]
    assert any(p["containerPort"] == 8080 for p in ports), \
        "containerPort 8080 not found"


def test_deployment_configmap_ref(by_kind):
    dep = by_kind["Deployment"]
    container = dep["spec"]["template"]["spec"]["containers"][0]
    env_from = container.get("envFrom", [])
    refs = [e["configMapRef"]["name"] for e in env_from if "configMapRef" in e]
    assert "webapi-config" in refs, "envFrom must reference webapi-config"


def test_deployment_readiness_probe_present(by_kind):
    dep = by_kind["Deployment"]
    container = dep["spec"]["template"]["spec"]["containers"][0]
    probe = container.get("readinessProbe")
    assert probe is not None, "readinessProbe must be present"
    assert probe["httpGet"]["path"] == "/healthz"
    assert probe["httpGet"]["port"] == 8080


def test_deployment_liveness_probe_present(by_kind):
    dep = by_kind["Deployment"]
    container = dep["spec"]["template"]["spec"]["containers"][0]
    probe = container.get("livenessProbe")
    assert probe is not None, "livenessProbe must be present"
    assert probe["httpGet"]["path"] == "/healthz"
    assert probe["httpGet"]["port"] == 8080


def test_liveness_initial_delay_greater_than_readiness(by_kind):
    dep = by_kind["Deployment"]
    container = dep["spec"]["template"]["spec"]["containers"][0]
    liveness_delay = container["livenessProbe"]["initialDelaySeconds"]
    readiness_delay = container["readinessProbe"]["initialDelaySeconds"]
    assert liveness_delay > readiness_delay, \
        "livenessProbe initialDelaySeconds must be greater than readinessProbe"


def test_deployment_resources_cpu_request(by_kind):
    dep = by_kind["Deployment"]
    container = dep["spec"]["template"]["spec"]["containers"][0]
    resources = container.get("resources", {})
    assert resources.get("requests", {}).get("cpu") == "250m"


def test_deployment_resources_mem_limit(by_kind):
    dep = by_kind["Deployment"]
    container = dep["spec"]["template"]["spec"]["containers"][0]
    resources = container.get("resources", {})
    assert resources.get("limits", {}).get("memory") == "256Mi"


# ── 3. Service structure ──────────────────────────────────────────────────────

def test_service_api_version(by_kind):
    svc = by_kind["Service"]
    assert svc["apiVersion"] == "v1"


def test_service_name(by_kind):
    svc = by_kind["Service"]
    assert svc["metadata"]["name"] == "webapi"


def test_service_type_cluster_ip(by_kind):
    svc = by_kind["Service"]
    assert svc["spec"]["type"] == "ClusterIP"


def test_service_selector_matches_pod_labels(by_kind):
    dep = by_kind["Deployment"]
    svc = by_kind["Service"]
    pod_labels = dep["spec"]["template"]["metadata"]["labels"]
    svc_selector = svc["spec"]["selector"]
    for k, v in svc_selector.items():
        assert pod_labels.get(k) == v, \
            f"Service selector key '{k}={v}' not in pod labels {pod_labels}"


def test_service_target_port_matches_container_port(by_kind):
    dep = by_kind["Deployment"]
    svc = by_kind["Service"]
    container = dep["spec"]["template"]["spec"]["containers"][0]
    container_port = container["ports"][0]["containerPort"]
    target_port = svc["spec"]["ports"][0]["targetPort"]
    assert container_port == target_port, \
        f"targetPort {target_port} != containerPort {container_port}"


# ── 4. ConfigMap structure ────────────────────────────────────────────────────

def test_configmap_api_version(by_kind):
    cm = by_kind["ConfigMap"]
    assert cm["apiVersion"] == "v1"


def test_configmap_name(by_kind):
    cm = by_kind["ConfigMap"]
    assert cm["metadata"]["name"] == "webapi-config"


def test_configmap_data_keys(by_kind):
    cm = by_kind["ConfigMap"]
    data = cm.get("data", {})
    assert "LOG_LEVEL" in data
    assert "TIMEOUT" in data
    assert "FEATURE_X" in data


def test_configmap_data_values_are_strings(by_kind):
    cm = by_kind["ConfigMap"]
    data = cm.get("data", {})
    for k, v in data.items():
        assert isinstance(v, str), f"ConfigMap key '{k}' value must be a string, got {type(v)}"


def test_configmap_data_correct_values(by_kind):
    cm = by_kind["ConfigMap"]
    data = cm.get("data", {})
    assert data["LOG_LEVEL"] == "INFO"
    assert data["TIMEOUT"] == "30"
    assert data["FEATURE_X"] == "true"


def test_configmap_name_matches_deployment_ref(by_kind):
    """The ConfigMap name must match what the Deployment's envFrom references."""
    dep = by_kind["Deployment"]
    cm = by_kind["ConfigMap"]
    container = dep["spec"]["template"]["spec"]["containers"][0]
    env_from = container.get("envFrom", [])
    refs = [e["configMapRef"]["name"] for e in env_from if "configMapRef" in e]
    assert cm["metadata"]["name"] in refs, \
        "ConfigMap name must be referenced in Deployment envFrom"


# ── 5. Cross-document consistency ─────────────────────────────────────────────

def test_document_order_deployment_first(docs):
    assert docs[0]["kind"] == "Deployment", "First document must be Deployment"


def test_document_order_service_second(docs):
    assert docs[1]["kind"] == "Service", "Second document must be Service"


def test_document_order_configmap_third(docs):
    assert docs[2]["kind"] == "ConfigMap", "Third document must be ConfigMap"
