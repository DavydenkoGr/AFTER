import yaml


def generate_k8s_manifests(name, image, port, replicas, env_vars, cpu_request, mem_limit):
    """Generate three Kubernetes YAML manifests: Deployment, Service, ConfigMap."""

    configmap_name = f"{name}-config"
    pod_labels = {"app": name}

    # --- Deployment ---
    deployment = {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {
            "name": name,
            "labels": {"app": name},
        },
        "spec": {
            "replicas": replicas,
            "selector": {
                "matchLabels": dict(pod_labels),
            },
            "template": {
                "metadata": {
                    "labels": dict(pod_labels),
                },
                "spec": {
                    "containers": [
                        {
                            "name": name,
                            "image": image,
                            "ports": [
                                {"containerPort": port},
                            ],
                            "envFrom": [
                                {"configMapRef": {"name": configmap_name}},
                            ],
                            "readinessProbe": {
                                "httpGet": {"path": "/healthz", "port": port},
                                "initialDelaySeconds": 5,
                                "periodSeconds": 10,
                            },
                            "livenessProbe": {
                                "httpGet": {"path": "/healthz", "port": port},
                                "initialDelaySeconds": 30,
                                "periodSeconds": 30,
                            },
                            "resources": {
                                "requests": {
                                    "cpu": cpu_request,
                                    "memory": "128Mi",
                                },
                                "limits": {
                                    "cpu": "500m",
                                    "memory": mem_limit,
                                },
                            },
                        }
                    ],
                },
            },
        },
    }

    # --- Service ---
    service = {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": {
            "name": name,
        },
        "spec": {
            "selector": dict(pod_labels),
            "ports": [
                {
                    "name": "http",
                    "port": 80,
                    "targetPort": port,
                }
            ],
            "type": "ClusterIP",
        },
    }

    # --- ConfigMap ---
    configmap = {
        "apiVersion": "v1",
        "kind": "ConfigMap",
        "metadata": {
            "name": configmap_name,
        },
        "data": {k: str(v) for k, v in env_vars.items()},
    }

    # Serialize all three documents separated by ---
    parts = [
        yaml.dump(deployment, default_flow_style=False),
        yaml.dump(service, default_flow_style=False),
        yaml.dump(configmap, default_flow_style=False),
    ]
    return "---\n".join(parts)


if __name__ == "__main__":
    result = generate_k8s_manifests(
        name="webapi",
        image="registry.example.com/webapi:1.2.3",
        port=8080,
        replicas=3,
        env_vars={"LOG_LEVEL": "INFO", "TIMEOUT": "30", "FEATURE_X": "true"},
        cpu_request="250m",
        mem_limit="256Mi",
    )
    with open("manifests.yaml", "w") as f:
        f.write(result)
    print("Written manifests.yaml")
