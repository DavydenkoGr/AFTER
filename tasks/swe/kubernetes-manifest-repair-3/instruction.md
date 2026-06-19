# Kubernetes Manifest Label Reconciliation and Repair

## Problem Statement

You are given a Kubernetes manifest (YAML) containing Services, Pods, and ConfigMaps. Your task is to:

1. **Validate** that Service selectors match Pod labels (exact string matching, case-sensitive)
2. **Validate** that Service targetPorts match container containerPorts in matched Pods
3. **Validate** that ConfigMap/Secret references (name and key) exist in the manifest
4. **Repair** mismatches by correcting Service selectors to match Pod labels
5. **Report** all mismatches with details: which Services have zero endpoints, field names, expected vs. actual values, and affected Pod names

## Input Format

**File**: `environment/data/manifest.yaml`

A multi-document YAML file containing:
- `Service` resources with `spec.selector` (dict of label key-value pairs) and `spec.ports[].targetPort` (port number or name)
- `Pod` resources with `metadata.labels` (dict of label key-value pairs) and `spec.containers[].ports[].containerPort` (port number)
- `ConfigMap` resources with `metadata.name` and `data` (dict of key-value pairs)

Example structure:
```yaml
apiVersion: v1
kind: Service
metadata:
  name: my-service
spec:
  selector:
    app: myapp
    tier: frontend
  ports:
  - port: 80
    targetPort: 8080
---
apiVersion: v1
kind: Pod
metadata:
  name: my-pod
  labels:
    app: myapp
    tier: backend
spec:
  containers:
  - name: app
    ports:
    - containerPort: 8080
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: my-config
data:
  key1: value1
```

## Output Format

**File 1**: `corrected_manifest.yaml`

The repaired manifest with:
- Service selectors corrected to match Pod labels
- All other fields preserved (order, comments, structure)
- Semantic validity maintained

**File 2**: `mismatch_report.json`

A structured JSON report with the following schema:
```json
{
  "summary": {
    "total_services": <int>,
    "services_with_zero_endpoints": <int>,
    "total_mismatches": <int>,
    "configmap_reference_errors": <int>
  },
  "mismatches": [
    {
      "service_name": "<string>",
      "service_namespace": "<string or null>",
      "mismatch_type": "label_selector_mismatch|targetport_mismatch|configmap_reference_error",
      "field": "<string>",
      "expected": "<string or dict>",
      "actual": "<string or dict>",
      "affected_pods": ["<pod_name>", ...],
      "zero_endpoints": <boolean>
    }
  ]
}
```

## Validation Rules

1. **Label-Selector Matching**:
   - Extract `metadata.labels` from each Pod (dict of strings)
   - Extract `spec.selector` from each Service (dict of strings)
   - A Pod matches a Service if all selector key-value pairs exist in the Pod's labels
   - Comparison is exact, case-sensitive, with whitespace trimmed from keys and values
   - If no Pods match, the Service has zero endpoints

2. **TargetPort Matching**:
   - For each matched Pod, verify that the Service's `spec.ports[].targetPort` matches a `containerPort` in the Pod's containers
   - targetPort can be a number or a port name (string)
   - If targetPort is a number, it must match a containerPort value exactly
   - If targetPort is a string, it must match a container's port name (if defined)

3. **ConfigMap References**:
   - Scan all Pod `spec.containers[].env[].valueFrom.configMapRef` and `spec.volumes[].configMap`
   - Verify that the referenced ConfigMap name exists in the manifest
   - If a specific key is referenced, verify it exists in the ConfigMap's `data`

4. **Repair Strategy**:
   - For each Service with zero endpoints, modify its `spec.selector` to match the labels of the first Pod that has a matching containerPort
   - If no Pod has a matching containerPort, report the mismatch and do not repair
   - Preserve all other manifest structure and fields

## Constraints

- Input YAML must be valid and parseable
- Output YAML must be valid and semantically equivalent to the repaired state
- All string comparisons are case-sensitive
- Whitespace in keys and values must be trimmed before comparison
- Report must include all mismatches, even if some are repaired
- The corrected manifest must preserve document order and structure
