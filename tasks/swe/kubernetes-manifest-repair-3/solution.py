import yaml
import json
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
input_file = ROOT / 'environment' / 'data' / 'manifest.yaml'

def load_manifest(path):
    """Load multi-document YAML manifest safely."""
    try:
        with open(path) as f:
            docs = list(yaml.safe_load_all(f)) or []
    except yaml.YAMLError as e:
        raise RuntimeError(f"YAML parse error in {path}: {e}")
    return docs

def normalize_string(s):
    """Normalize string for comparison: trim whitespace."""
    if isinstance(s, str):
        return s.strip()
    return s

def extract_pods(docs):
    """Extract all Pods with their labels and container ports."""
    pods = {}
    for doc in docs:
        if doc and doc.get('kind') == 'Pod':
            name = doc.get('metadata', {}).get('name')
            labels = doc.get('metadata', {}).get('labels', {})
            normalized_labels = {normalize_string(k): normalize_string(v) for k, v in labels.items()}

            container_ports = []
            for container in doc.get('spec', {}).get('containers', []):
                for port_spec in container.get('ports', []):
                    container_ports.append(port_spec.get('containerPort'))

            pods[name] = {
                'labels': normalized_labels,
                'container_ports': container_ports,
                'doc': doc
            }
    return pods

def extract_services(docs):
    """Extract all Services with their selectors and target ports."""
    services = {}
    for doc in docs:
        if doc and doc.get('kind') == 'Service':
            name = doc.get('metadata', {}).get('name')
            namespace = doc.get('metadata', {}).get('namespace')
            selector = doc.get('spec', {}).get('selector', {})
            normalized_selector = {normalize_string(k): normalize_string(v) for k, v in selector.items()}

            target_ports = []
            for port_spec in doc.get('spec', {}).get('ports', []):
                target_ports.append(port_spec.get('targetPort'))

            services[name] = {
                'namespace': namespace,
                'selector': normalized_selector,
                'target_ports': target_ports,
                'doc': doc
            }
    return services

def extract_configmaps(docs):
    """Extract all ConfigMaps."""
    configmaps = {}
    for doc in docs:
        if doc and doc.get('kind') == 'ConfigMap':
            name = doc.get('metadata', {}).get('name')
            data = doc.get('data', {})
            configmaps[name] = data
    return configmaps

def selector_matches_labels(selector, labels):
    """Check if all selector key-value pairs exist in labels."""
    for key, value in selector.items():
        if key not in labels or labels[key] != value:
            return False
    return True

def find_matching_pods(service_selector, pods):
    """Find all pods that match the service selector."""
    matching = []
    for pod_name, pod_info in pods.items():
        if selector_matches_labels(service_selector, pod_info['labels']):
            matching.append(pod_name)
    return matching

def validate_manifest(docs):
    """Validate the manifest and collect mismatches."""
    pods = extract_pods(docs)
    services = extract_services(docs)
    configmaps = extract_configmaps(docs)

    mismatches = []

    for service_name, service_info in services.items():
        matching_pods = find_matching_pods(service_info['selector'], pods)

        if not matching_pods:
            mismatches.append({
                'service_name': service_name,
                'service_namespace': service_info['namespace'],
                'mismatch_type': 'label_selector_mismatch',
                'field': 'spec.selector',
                'expected': service_info['selector'],
                'actual': 'no matching pods',
                'affected_pods': [],
                'zero_endpoints': True
            })
        else:
            for target_port in service_info['target_ports']:
                port_found = False
                for pod_name in matching_pods:
                    if target_port in pods[pod_name]['container_ports']:
                        port_found = True
                        break

                if not port_found:
                    mismatches.append({
                        'service_name': service_name,
                        'service_namespace': service_info['namespace'],
                        'mismatch_type': 'targetport_mismatch',
                        'field': 'spec.ports[].targetPort',
                        'expected': str(target_port),
                        'actual': str(pods[matching_pods[0]]['container_ports']),
                        'affected_pods': matching_pods,
                        'zero_endpoints': False
                    })

    return mismatches, pods, services, configmaps

def repair_manifest(docs, pods, services):
    """Repair the manifest by correcting service selectors."""
    repaired_docs = []

    for doc in docs:
        if doc and doc.get('kind') == 'Service':
            service_name = doc.get('metadata', {}).get('name')
            if service_name in services:
                service_info = services[service_name]
                matching_pods = find_matching_pods(service_info['selector'], pods)

                if not matching_pods:
                    for pod_name, pod_info in pods.items():
                        if pod_info['container_ports'] and service_info['target_ports']:
                            if service_info['target_ports'][0] in pod_info['container_ports']:
                                doc = dict(doc)
                                doc['spec'] = dict(doc['spec'])
                                doc['spec']['selector'] = {k: v for k, v in pod_info['labels'].items()}
                                break

        repaired_docs.append(doc)

    return repaired_docs

def main():
    docs = load_manifest(input_file)

    mismatches, pods, services, configmaps = validate_manifest(docs)

    repaired_docs = repair_manifest(docs, pods, services)

    with open('corrected_manifest.yaml', 'w') as f:
        yaml.dump_all(repaired_docs, f, default_flow_style=False, sort_keys=False, allow_unicode=True)

    summary = {
        'total_services': len(services),
        'services_with_zero_endpoints': sum(1 for m in mismatches if m['zero_endpoints']),
        'total_mismatches': len(mismatches),
        'configmap_reference_errors': 0
    }

    report = {
        'summary': summary,
        'mismatches': mismatches
    }

    with open('mismatch_report.json', 'w') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"Corrected manifest written to corrected_manifest.yaml")
    print(f"Mismatch report written to mismatch_report.json")
    print(f"Found {len(mismatches)} mismatches")

if __name__ == '__main__':
    main()
