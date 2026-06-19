#!/usr/bin/env python3
"""INFRA-H1: K8s Deployment Troubleshooter — diagnose and fix 5 issues."""
import json
import yaml
from pathlib import Path

# Cwd at run = <task>/output/
# Read inputs from ../environment/data/
MANIFESTS_IN = Path("../environment/data/manifests")
KUBECTL_IN = Path("../environment/data/kubectl_output")

# Write outputs to bare names (land in output/)
FIXED_OUT = Path("fixed_manifests")
FIXED_OUT.mkdir(exist_ok=True)

# Load all manifests
deployment = yaml.safe_load((MANIFESTS_IN / "deployment.yaml").read_text())
service = yaml.safe_load((MANIFESTS_IN / "service.yaml").read_text())
configmap = yaml.safe_load((MANIFESTS_IN / "configmap.yaml").read_text())
ingress = yaml.safe_load((MANIFESTS_IN / "ingress.yaml").read_text())
hpa = yaml.safe_load((MANIFESTS_IN / "hpa.yaml").read_text())

# Issue 1: Service selector mismatch
service["spec"]["selector"]["app"] = "ml-service"

# Issue 2: Memory limit too low
deployment["spec"]["template"]["spec"]["containers"][0]["resources"]["limits"]["memory"] = "512Mi"
deployment["spec"]["template"]["spec"]["containers"][0]["resources"]["requests"]["memory"] = "256Mi"

# Issue 3: ConfigMap mount path wrong
deployment["spec"]["template"]["spec"]["containers"][0]["volumeMounts"][0]["mountPath"] = "/app/config"

# Issue 4: Ingress pathType wrong for regex
ingress["spec"]["rules"][0]["http"]["paths"][0]["pathType"] = "ImplementationSpecific"

# Issue 5: HPA targets CPU instead of memory
hpa["spec"]["metrics"][0]["resource"]["name"] = "memory"
hpa["spec"]["metrics"][0]["resource"]["target"]["averageUtilization"] = 70

# Write fixed manifests
(FIXED_OUT / "deployment.yaml").write_text(yaml.dump(deployment, default_flow_style=False))
(FIXED_OUT / "service.yaml").write_text(yaml.dump(service, default_flow_style=False))
(FIXED_OUT / "configmap.yaml").write_text(yaml.dump(configmap, default_flow_style=False))
(FIXED_OUT / "ingress.yaml").write_text(yaml.dump(ingress, default_flow_style=False))
(FIXED_OUT / "hpa.yaml").write_text(yaml.dump(hpa, default_flow_style=False))

# Write diagnosis
diagnosis = {
    "issues": [
        {
            "id": 1,
            "manifest": "service.yaml",
            "field": "spec.selector.app",
            "symptom": "Service cannot find pods — MissingEndpoints warning",
            "root_cause": "Service selector 'app: ml-api' does not match Deployment label 'app: ml-service'",
            "fix": "Change service selector to 'app: ml-service' to match Deployment labels"
        },
        {
            "id": 2,
            "manifest": "deployment.yaml",
            "field": "spec.template.spec.containers[0].resources.limits.memory",
            "symptom": "Containers crash with OOMKilled (exit code 137)",
            "root_cause": "Memory limit 128Mi is too low — model alone needs ~450Mi",
            "fix": "Increase memory limit to at least 512Mi (and request to 256Mi)"
        },
        {
            "id": 3,
            "manifest": "deployment.yaml",
            "field": "spec.template.spec.containers[0].volumeMounts[0].mountPath",
            "symptom": "FileNotFoundError: /app/config/settings.yaml not found",
            "root_cause": "ConfigMap mounted at /etc/config but app reads from /app/config",
            "fix": "Change volumeMount mountPath from /etc/config to /app/config"
        },
        {
            "id": 4,
            "manifest": "ingress.yaml",
            "field": "spec.rules[0].http.paths[0].pathType",
            "symptom": "Ingress regex path /api/v1(.*) not working with pathType Prefix",
            "root_cause": "pathType 'Prefix' ignores regex — must use 'ImplementationSpecific' for nginx regex",
            "fix": "Change pathType from 'Prefix' to 'ImplementationSpecific'"
        },
        {
            "id": 5,
            "manifest": "hpa.yaml",
            "field": "spec.metrics[0].resource.name",
            "symptom": "HPA reports CPU at 10% — no scaling triggered while app is OOM",
            "root_cause": "HPA scales on CPU but app is memory-bound (CPU 10%, Memory 95%)",
            "fix": "Change HPA metric from cpu to memory (or add memory metric)"
        }
    ],
    "dependency_chain": "Issue 1 (service selector) prevents traffic routing. Issue 3 (config mount) causes app to use defaults. Issue 2 (memory limit) causes OOM crashes. Issue 5 (HPA metric) prevents autoscaling from helping. Issue 4 (ingress pathType) breaks external routing. All must be fixed for the service to work."
}

Path("diagnosis.json").write_text(json.dumps(diagnosis, indent=2))

print("Fixed manifests written to fixed_manifests/")
print("Diagnosis written to diagnosis.json")
