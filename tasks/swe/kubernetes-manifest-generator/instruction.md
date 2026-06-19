## Generate Kubernetes Manifests

Write a Python script (`solution.py`) that defines and calls a function to generate a set of three Kubernetes YAML manifests for a given service configuration, then writes the result to a file named `manifests.yaml`.

### Function Signature

The function must accept these parameters (in order):
- `name` (str): the service name
- `image` (str): the container image reference
- `port` (int): the port the container listens on
- `replicas` (int): the desired number of pod replicas
- `env_vars` (dict): a mapping of environment variable names to string values
- `cpu_request` (str): CPU resource request (e.g. `"100m"`)
- `mem_limit` (str): memory resource limit (e.g. `"512Mi"`)

### Output

The function must return a single string containing **three YAML documents** separated by `---`, in this order:
1. A Deployment
2. A Service
3. A ConfigMap

The script must call the function with these exact arguments and write the returned string to `manifests.yaml`:
- `name = "webapi"`
- `image = "registry.example.com/webapi:1.2.3"`
- `port = 8080`
- `replicas = 3`
- `env_vars = {"LOG_LEVEL": "INFO", "TIMEOUT": "30", "FEATURE_X": "true"}`
- `cpu_request = "250m"`
- `mem_limit = "256Mi"`

### Consistency Requirements

The three manifests must be internally consistent:

1. **Deployment**
   - `apiVersion: apps/v1`, `kind: Deployment`
   - `metadata.name` equals `name`
   - `spec.replicas` equals `replicas`
   - `spec.selector.matchLabels` must exactly match `spec.template.metadata.labels`
   - The pod template must have a label `app: <name>`
   - The container must use the given `image` and expose `containerPort` equal to `port`
   - The container must reference the ConfigMap via `envFrom`/`configMapRef` using the name `<name>-config`
   - Both a **readiness probe** and a **liveness probe** must be present, each using HTTP GET on path `/healthz` at the container port; the liveness probe must have a longer `initialDelaySeconds` than the readiness probe
   - A `resources` block must be present with `requests.cpu` set to `cpu_request` and `limits.memory` set to `mem_limit`

2. **Service**
   - `apiVersion: v1`, `kind: Service`
   - `metadata.name` equals `name`
   - `spec.selector` must match the pod template labels (i.e. `{app: <name>}`)
   - `spec.ports[0].targetPort` must equal the container's `containerPort`
   - `spec.type` must be `ClusterIP`

3. **ConfigMap**
   - `apiVersion: v1`, `kind: ConfigMap`
   - `metadata.name` equals `<name>-config`
   - `data` must contain every key-value pair from `env_vars` as flat strings

### Constraints
- Use PyYAML (`import yaml`) to serialize the manifests
- All three documents must be parseable by `yaml.safe_load_all`
- No external network calls; no Docker daemon required
