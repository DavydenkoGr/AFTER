"""Tests for INFRA-H2-terraform-migration: Terraform + Monitoring Migration."""
import json
import pytest
import yaml
from pathlib import Path


@pytest.fixture(scope="session", autouse=True)
def run_solution():
    """Generate data and run solution before tests."""
    pass


OUTPUT = Path("output")


def test_main_tf_valid_json_with_resources():
    """main.tf exists and is valid JSON with compute and firewall resources."""
    p = OUTPUT / "main.tf"
    assert p.exists(), "main.tf not found in output/"
    data = json.loads(p.read_text())
    assert isinstance(data, dict), "main.tf must be a JSON object"
    assert "resource" in data, "main.tf must have a 'resource' key"


def test_main_tf_has_compute_and_firewall():
    """main.tf contains at least 3 compute instances and 3 firewall rules."""
    data = json.loads((OUTPUT / "main.tf").read_text())
    resources = data["resource"]

    # Check compute instances
    compute_key = None
    for key in resources:
        if "instance" in key.lower():
            compute_key = key
            break
    assert compute_key is not None, "No compute instance resources found in main.tf"
    compute_instances = resources[compute_key]
    assert len(compute_instances) >= 3, (
        f"Expected at least 3 compute instances, got {len(compute_instances)}"
    )

    # Check firewall rules
    firewall_key = None
    for key in resources:
        if "firewall" in key.lower():
            firewall_key = key
            break
    assert firewall_key is not None, "No firewall resources found in main.tf"
    firewalls = resources[firewall_key]
    assert len(firewalls) >= 3, (
        f"Expected at least 3 firewall rules, got {len(firewalls)}"
    )


def test_alerts_yml_valid_with_rules():
    """alerts.yml is valid YAML with at least 4 alerting rules."""
    p = OUTPUT / "alerts.yml"
    assert p.exists(), "alerts.yml not found in output/"
    data = yaml.safe_load(p.read_text())
    assert isinstance(data, dict), "alerts.yml must be a YAML mapping"
    assert "groups" in data, "alerts.yml must have 'groups' key"

    total_rules = 0
    for group in data["groups"]:
        total_rules += len(group.get("rules", []))
    assert total_rules >= 4, (
        f"Expected at least 4 alerting rules, got {total_rules}"
    )


def test_dashboard_json_valid_with_panels():
    """dashboard.json is valid JSON with at least 4 panels."""
    p = OUTPUT / "dashboard.json"
    assert p.exists(), "dashboard.json not found in output/"
    data = json.loads(p.read_text())
    assert isinstance(data, dict), "dashboard.json must be a JSON object"
    assert "panels" in data, "dashboard.json must have 'panels' key"
    assert len(data["panels"]) >= 4, (
        f"Expected at least 4 panels, got {len(data['panels'])}"
    )


def test_migration_report_resources():
    """migration_report.json resources_extracted >= 8."""
    p = OUTPUT / "migration_report.json"
    assert p.exists(), "migration_report.json not found in output/"
    data = json.loads(p.read_text())
    assert "resources_extracted" in data, "migration_report.json must have 'resources_extracted'"
    assert data["resources_extracted"] >= 8, (
        f"Expected resources_extracted >= 8, got {data['resources_extracted']}"
    )
    assert "manual_steps" in data, "migration_report.json must have 'manual_steps'"
    assert isinstance(data["manual_steps"], list), "manual_steps must be a list"


def test_policy_report_and_security_controls():
    """Terraform must incorporate the separate security/cost policy inputs."""
    tf = json.loads((OUTPUT / "main.tf").read_text())
    truth = json.loads(Path("tests/.ground_truth_migration.json").read_text())
    report = json.loads((OUTPUT / "policy_report.json").read_text())
    assert report["required_labels"] == truth["required_labels"]
    assert report["bucket_uniform_access"] is True
    assert "no public ssh ingress" in report["security_requirements_applied"]

    resources = tf["resource"]
    instances = resources["google_compute_instance"]
    for body in instances.values():
        assert body.get("labels") == truth["required_labels"]
        scopes = body.get("service_account", {}).get("scopes", [])
        assert truth["service_account_scope"] in scopes

    buckets = resources["google_storage_bucket"]
    assert any(body.get("uniform_bucket_level_access") is True for body in buckets.values())


def test_alerts_have_expr_and_for_fields():
    """Each alert in alerts.yml must have 'expr' and 'for' fields (Prometheus format)."""
    data = yaml.safe_load((OUTPUT / "alerts.yml").read_text())
    for group in data["groups"]:
        for rule in group.get("rules", []):
            alert_name = rule.get("alert", "unknown")
            assert "expr" in rule, f"Alert '{alert_name}' missing 'expr' field"
            assert "for" in rule, f"Alert '{alert_name}' missing 'for' field"


# ---------------------------------------------------------------------------
# Migration preservation invariants (source deploy.sh -> target main.tf).
# A migration verifier must check that resource identities and load-bearing
# properties from the manual script survive into Terraform — not just that
# files exist or counts hit a threshold (skills/migrations/SKILL.md).
# ---------------------------------------------------------------------------

def _flatten_resources(tf_data):
    """Yield (resource_type, instance_name, body) triples from a Terraform JSON dict."""
    resources = tf_data.get("resource", {})
    for rtype, instances in resources.items():
        if not isinstance(instances, dict):
            continue
        for iname, body in instances.items():
            if isinstance(body, dict):
                yield rtype, iname, body


def test_vpc_name_preserved_from_deploy_sh():
    """The VPC name 'ml-platform-vpc' from deploy.sh must appear in main.tf as a network resource."""
    data = json.loads((OUTPUT / "main.tf").read_text())
    network_names = [
        body.get("name")
        for rtype, _iname, body in _flatten_resources(data)
        if "network" in rtype.lower() and "subnet" not in rtype.lower()
    ]
    assert "ml-platform-vpc" in network_names, (
        f"VPC name 'ml-platform-vpc' from deploy.sh NETWORK_NAME was not preserved. "
        f"Got network names: {network_names}"
    )


def test_both_subnets_preserved_with_cidrs():
    """Both subnets from deploy.sh ('web-subnet' 10.0.1.0/24, 'backend-subnet' 10.0.2.0/24) must be preserved."""
    data = json.loads((OUTPUT / "main.tf").read_text())
    subnet_map = {}
    for rtype, _iname, body in _flatten_resources(data):
        if "subnetwork" in rtype.lower() or "subnet" in rtype.lower() and "network" in rtype.lower():
            name = body.get("name")
            cidr = body.get("ip_cidr_range") or body.get("cidr_block") or body.get("ip_range")
            if name:
                subnet_map[name] = cidr

    assert "web-subnet" in subnet_map, (
        f"Subnet 'web-subnet' from deploy.sh was not preserved. Got subnets: {list(subnet_map)}"
    )
    assert subnet_map["web-subnet"] == "10.0.1.0/24", (
        f"web-subnet CIDR not preserved: expected 10.0.1.0/24, got {subnet_map['web-subnet']!r}"
    )

    assert "backend-subnet" in subnet_map, (
        f"Subnet 'backend-subnet' from deploy.sh was not preserved. Got subnets: {list(subnet_map)}"
    )
    assert subnet_map["backend-subnet"] == "10.0.2.0/24", (
        f"backend-subnet CIDR not preserved: expected 10.0.2.0/24, got {subnet_map['backend-subnet']!r}"
    )


def test_storage_bucket_name_preserved():
    """The storage bucket 'ml-platform-artifacts-prod' from deploy.sh must be preserved."""
    data = json.loads((OUTPUT / "main.tf").read_text())
    bucket_names = [
        body.get("name")
        for rtype, _iname, body in _flatten_resources(data)
        if "bucket" in rtype.lower() or "storage" in rtype.lower()
    ]
    assert "ml-platform-artifacts-prod" in bucket_names, (
        f"Storage bucket 'ml-platform-artifacts-prod' from deploy.sh BUCKET_NAME was not preserved. "
        f"Got bucket names: {bucket_names}"
    )


def test_gpu_accelerator_attached_to_api_server():
    """The api-server instance must keep its nvidia-tesla-t4 (count=1) accelerator from deploy.sh."""
    data = json.loads((OUTPUT / "main.tf").read_text())

    api_body = None
    for rtype, _iname, body in _flatten_resources(data):
        if "instance" not in rtype.lower():
            continue
        # Match by canonical instance name (deploy.sh used 'api-server-1').
        if body.get("name") == "api-server-1":
            api_body = body
            break

    assert api_body is not None, (
        "Compute instance with name 'api-server-1' (from deploy.sh) not found in main.tf"
    )

    # Accept either a list of accelerator dicts or a single dict — both are
    # valid Terraform shapes — but require type and count to match deploy.sh.
    accel = api_body.get("guest_accelerator") or api_body.get("accelerator")
    assert accel, (
        f"api-server-1 has no guest_accelerator/accelerator field; deploy.sh attached "
        f"--accelerator=type=nvidia-tesla-t4,count=1. Body keys: {sorted(api_body)}"
    )
    accel_list = accel if isinstance(accel, list) else [accel]
    matched = [
        a for a in accel_list
        if isinstance(a, dict)
        and a.get("type") == "nvidia-tesla-t4"
        and int(a.get("count", 0)) == 1
    ]
    assert matched, (
        f"api-server-1 accelerator does not preserve type=nvidia-tesla-t4 count=1 from "
        f"deploy.sh. Got: {accel!r}"
    )


def test_three_firewall_source_ranges_preserved():
    """The three firewall source-range sets from deploy.sh must each appear in main.tf firewalls."""
    data = json.loads((OUTPUT / "main.tf").read_text())

    # Collect source_ranges (as frozensets) from every firewall resource so the
    # check is independent of resource-instance ordering / names.
    fw_source_ranges = []
    for rtype, _iname, body in _flatten_resources(data):
        if "firewall" not in rtype.lower():
            continue
        ranges = body.get("source_ranges") or body.get("source_range")
        if ranges is None:
            continue
        if isinstance(ranges, str):
            ranges = [ranges]
        fw_source_ranges.append(frozenset(ranges))

    # deploy.sh creates exactly these three source-range sets, one per rule:
    #   allow-http        -> 0.0.0.0/0
    #   allow-internal    -> 10.0.0.0/16
    #   allow-health-check-> 130.211.0.0/22, 35.191.0.0/16
    expected = [
        frozenset({"0.0.0.0/0"}),
        frozenset({"10.0.0.0/16"}),
        frozenset({"130.211.0.0/22", "35.191.0.0/16"}),
    ]
    for exp in expected:
        assert exp in fw_source_ranges, (
            f"Firewall source-range set {sorted(exp)!r} from deploy.sh was not preserved. "
            f"Got firewall source ranges: {[sorted(s) for s in fw_source_ranges]}"
        )
