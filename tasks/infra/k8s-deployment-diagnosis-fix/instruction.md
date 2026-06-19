# Diagnosing and Fixing a K8s Deployment

The directory `manifests` contains 5 Kubernetes manifests for an ML API service:
- `deployment.yaml` — application deployment
- `service.yaml` — service for accessing pods
- `configmap.yaml` — application configuration
- `ingress.yaml` — traffic routing rules
- `hpa.yaml` — horizontal pod autoscaling

The directory `kubectl_output` contains results of diagnostic commands:
- `describe_pods.txt` — output of `kubectl describe pods`
- `events.txt` — output of `kubectl get events`
- `logs.txt` — output of `kubectl logs`

## Task

The service is not working. You need to find and fix **5 interrelated issues** in the manifests,
using the simulated kubectl output for diagnosis.

## What to do

1. Examine the manifests in `manifests` and the kubectl output in `kubectl_output`.
2. Find 5 issues and fix the manifests.
3. Save the fixed manifests to `fixed_manifests` (same file names).
4. Write a diagnostic report to `diagnosis.json` in the following format:

```json
{
  "issues": [
    {
      "id": 1,
      "manifest": "file name",
      "field": "path to the field in YAML",
      "symptom": "observed symptom",
      "root_cause": "root cause",
      "fix": "description of the fix"
    }
  ],
  "dependency_chain": "description of how the issues are related to each other"
}
```

## Symptom hints

- Pods are not receiving traffic from the service
- Containers crash with OOMKilled
- Application cannot find configuration files
- Ingress does not route regex paths correctly
- Autoscaling does not trigger even though the application is overloaded

## Input data

- Manifests: `manifests`
- kubectl output: `kubectl_output`

## Output data

- Fixed manifests: `fixed_manifests` (deployment.yaml, service.yaml, configmap.yaml, ingress.yaml, hpa.yaml)
- `diagnosis.json` — report on the found issues
