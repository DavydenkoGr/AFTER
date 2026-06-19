"""INFRA-H1: Generate broken K8s manifests and simulated kubectl output."""
import json
import textwrap
from pathlib import Path

SEED = 42  # deterministic (no randomness needed for this task)

OUT = Path("environment/data")
MANIFESTS = OUT / "manifests"
KUBECTL = OUT / "kubectl_output"

for d in [MANIFESTS, KUBECTL]:
    d.mkdir(parents=True, exist_ok=True)

# --- Bug 1: Label mismatch ---
# Deployment uses app: ml-service, but Service selector uses app: ml-api
(MANIFESTS / "deployment.yaml").write_text(textwrap.dedent("""\
    apiVersion: apps/v1
    kind: Deployment
    metadata:
      name: ml-api-deployment
      namespace: production
      labels:
        app: ml-service
    spec:
      replicas: 3
      selector:
        matchLabels:
          app: ml-service
      template:
        metadata:
          labels:
            app: ml-service
        spec:
          containers:
            - name: ml-api
              image: registry.example.com/ml-api:v2.1.0
              ports:
                - containerPort: 8080
              resources:
                requests:
                  cpu: "100m"
                  memory: "64Mi"
                limits:
                  cpu: "500m"
                  memory: "128Mi"
              volumeMounts:
                - name: config-volume
                  mountPath: /etc/config
              env:
                - name: CONFIG_PATH
                  value: /app/config/settings.yaml
                - name: LOG_LEVEL
                  value: INFO
              livenessProbe:
                httpGet:
                  path: /healthz
                  port: 8080
                initialDelaySeconds: 10
                periodSeconds: 5
              readinessProbe:
                httpGet:
                  path: /ready
                  port: 8080
                initialDelaySeconds: 5
                periodSeconds: 3
          volumes:
            - name: config-volume
              configMap:
                name: ml-api-config
"""))

# --- Bug 1 (continued): Service selector doesn't match Deployment labels ---
(MANIFESTS / "service.yaml").write_text(textwrap.dedent("""\
    apiVersion: v1
    kind: Service
    metadata:
      name: ml-api-service
      namespace: production
    spec:
      type: ClusterIP
      selector:
        app: ml-api
      ports:
        - protocol: TCP
          port: 80
          targetPort: 8080
"""))

# --- Bug 3: ConfigMap mounted at /etc/config but app reads from /app/config ---
(MANIFESTS / "configmap.yaml").write_text(textwrap.dedent("""\
    apiVersion: v1
    kind: ConfigMap
    metadata:
      name: ml-api-config
      namespace: production
    data:
      settings.yaml: |
        model:
          name: gradient-boosting-v2
          version: "2.1.0"
          batch_size: 64
          max_concurrent_requests: 10
        logging:
          level: INFO
          format: json
        cache:
          enabled: true
          ttl_seconds: 300
"""))

# --- Bug 4: Ingress path regex with wrong pathType ---
(MANIFESTS / "ingress.yaml").write_text(textwrap.dedent("""\
    apiVersion: networking.k8s.io/v1
    kind: Ingress
    metadata:
      name: ml-api-ingress
      namespace: production
      annotations:
        nginx.ingress.kubernetes.io/rewrite-target: /$1
    spec:
      ingressClassName: nginx
      rules:
        - host: api.ml-platform.example.com
          http:
            paths:
              - path: /api/v1(.*)
                pathType: Prefix
                backend:
                  service:
                    name: ml-api-service
                    port:
                      number: 80
"""))

# --- Bug 5: HPA targets CPU but app is memory-bound ---
(MANIFESTS / "hpa.yaml").write_text(textwrap.dedent("""\
    apiVersion: autoscaling/v2
    kind: HorizontalPodAutoscaler
    metadata:
      name: ml-api-hpa
      namespace: production
    spec:
      scaleTargetRef:
        apiVersion: apps/v1
        kind: Deployment
        name: ml-api-deployment
      minReplicas: 2
      maxReplicas: 10
      metrics:
        - type: Resource
          resource:
            name: cpu
            target:
              type: Utilization
              averageUtilization: 50
"""))

# --- Simulated kubectl output ---
(KUBECTL / "describe_pods.txt").write_text(textwrap.dedent("""\
    Name:         ml-api-deployment-7b8f9d6c4a-x2k9m
    Namespace:    production
    Status:       Running
    IP:           10.244.2.15
    Labels:       app=ml-service
                  pod-template-hash=7b8f9d6c4a
    Containers:
      ml-api:
        Image:          registry.example.com/ml-api:v2.1.0
        State:          Waiting
          Reason:       CrashLoopBackOff
        Last State:     Terminated
          Reason:       OOMKilled
          Exit Code:    137
        Resources:
          Requests:
            cpu:        100m
            memory:     64Mi
          Limits:
            cpu:        500m
            memory:     128Mi
        Mounts:
          /etc/config from config-volume (ro)
    Conditions:
      Type           Status
      Ready          False
      ContainersReady False
    Resource Usage (from metrics-server):
      CPU:     48m (10% of limit)
      Memory:  122Mi (95% of limit)
    Events:
      Type     Reason     Age    Message
      Warning  OOMKilled  2m     Container ml-api exceeded memory limit
      Warning  BackOff    1m     Back-off restarting failed container

    ---

    Name:         ml-api-deployment-7b8f9d6c4a-p4n7j
    Namespace:    production
    Status:       Running
    IP:           10.244.1.22
    Labels:       app=ml-service
                  pod-template-hash=7b8f9d6c4a
    Containers:
      ml-api:
        Image:          registry.example.com/ml-api:v2.1.0
        State:          Waiting
          Reason:       CrashLoopBackOff
        Last State:     Terminated
          Reason:       OOMKilled
          Exit Code:    137
        Resources:
          Requests:
            cpu:        100m
            memory:     64Mi
          Limits:
            cpu:        500m
            memory:     128Mi
        Mounts:
          /etc/config from config-volume (ro)
    Resource Usage (from metrics-server):
      CPU:     52m (10% of limit)
      Memory:  125Mi (98% of limit)
"""))

(KUBECTL / "events.txt").write_text(textwrap.dedent("""\
    LAST SEEN   TYPE      REASON              OBJECT                                    MESSAGE
    3m          Warning   OOMKilled           pod/ml-api-deployment-7b8f9d6c4a-x2k9m   Container ml-api exceeded memory limit (128Mi)
    3m          Warning   OOMKilled           pod/ml-api-deployment-7b8f9d6c4a-p4n7j   Container ml-api exceeded memory limit (128Mi)
    2m          Warning   BackOff             pod/ml-api-deployment-7b8f9d6c4a-x2k9m   Back-off restarting failed container
    2m          Warning   BackOff             pod/ml-api-deployment-7b8f9d6c4a-p4n7j   Back-off restarting failed container
    5m          Warning   FailedScheduling    pod/ml-api-deployment-7b8f9d6c4a-r8w3q   0/3 nodes are available: insufficient memory
    4m          Warning   MissingEndpoints    service/ml-api-service                    Unable to find endpoints for service (selector: app=ml-api, but pods have label app=ml-service)
    1m          Normal    ScalingNotNeeded    horizontalpodautoscaler/ml-api-hpa        Current CPU utilization (10%) is below target (50%), no scaling needed
    1m          Warning   HighMemoryUsage     pod/ml-api-deployment-7b8f9d6c4a-x2k9m   Memory usage at 95% of limit
"""))

(KUBECTL / "logs.txt").write_text(textwrap.dedent("""\
    2024-01-15T10:23:01Z [INFO]  Starting ML API server v2.1.0...
    2024-01-15T10:23:01Z [INFO]  Loading configuration from /app/config/settings.yaml
    2024-01-15T10:23:01Z [ERROR] FileNotFoundError: /app/config/settings.yaml not found
    2024-01-15T10:23:01Z [WARN]  Falling back to default configuration
    2024-01-15T10:23:02Z [INFO]  Loading model: gradient-boosting-v2
    2024-01-15T10:23:03Z [INFO]  Model loaded successfully, memory usage: 450Mi
    2024-01-15T10:23:03Z [WARN]  Memory usage is 90% of container limit (128Mi)
    2024-01-15T10:23:04Z [INFO]  Server started on port 8080
    2024-01-15T10:23:15Z [INFO]  Received inference request batch (size=64)
    2024-01-15T10:23:15Z [ERROR] OutOfMemoryError: unable to allocate 32Mi for inference batch
    2024-01-15T10:23:15Z [FATAL] Container killed by OOM killer (exit code 137)
    ---
    2024-01-15T10:24:01Z [INFO]  Starting ML API server v2.1.0... (restart #1)
    2024-01-15T10:24:01Z [INFO]  Loading configuration from /app/config/settings.yaml
    2024-01-15T10:24:01Z [ERROR] FileNotFoundError: /app/config/settings.yaml not found
    2024-01-15T10:24:01Z [WARN]  Falling back to default configuration
    2024-01-15T10:24:02Z [INFO]  Loading model: gradient-boosting-v2
    2024-01-15T10:24:03Z [FATAL] Container killed by OOM killer (exit code 137)
"""))

# --- Ground truth ---
ground_truth = {
    "n_issues": 5,
    "issues": [
        {
            "id": 1,
            "manifest": "service.yaml",
            "field": "spec.selector.app",
            "symptom": "Service cannot find pods — MissingEndpoints warning",
            "root_cause": "Service selector 'app: ml-api' does not match Deployment label 'app: ml-service'",
            "fix": "Change service selector to 'app: ml-service' to match Deployment labels",
        },
        {
            "id": 2,
            "manifest": "deployment.yaml",
            "field": "spec.template.spec.containers[0].resources.limits.memory",
            "symptom": "Containers crash with OOMKilled (exit code 137)",
            "root_cause": "Memory limit 128Mi is too low — model alone needs ~450Mi",
            "fix": "Increase memory limit to at least 512Mi (and request to 256Mi)",
        },
        {
            "id": 3,
            "manifest": "deployment.yaml",
            "field": "spec.template.spec.containers[0].volumeMounts[0].mountPath",
            "symptom": "FileNotFoundError: /app/config/settings.yaml not found",
            "root_cause": "ConfigMap mounted at /etc/config but app reads from /app/config",
            "fix": "Change volumeMount mountPath from /etc/config to /app/config",
        },
        {
            "id": 4,
            "manifest": "ingress.yaml",
            "field": "spec.rules[0].http.paths[0].pathType",
            "symptom": "Ingress regex path /api/v1(.*) not working with pathType Prefix",
            "root_cause": "pathType 'Prefix' ignores regex — must use 'ImplementationSpecific' for nginx regex",
            "fix": "Change pathType from 'Prefix' to 'ImplementationSpecific'",
        },
        {
            "id": 5,
            "manifest": "hpa.yaml",
            "field": "spec.metrics[0].resource.name",
            "symptom": "HPA reports CPU at 10% — no scaling triggered while app is OOM",
            "root_cause": "HPA scales on CPU but app is memory-bound (CPU 10%, Memory 95%)",
            "fix": "Change HPA metric from cpu to memory (or add memory metric)",
        },
    ],
}

Path("tests/.ground_truth_issues.json").write_text(json.dumps(ground_truth, indent=2))

print(f"INFRA-H1: generated K8s manifests in {MANIFESTS}")
print(f"INFRA-H1: generated kubectl output in {KUBECTL}")
print(f"INFRA-H1: ground truth saved to .ground_truth_issues.json")
