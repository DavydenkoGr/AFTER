import json
import yaml
from pathlib import Path


def test_corrected_manifest_exists():
    """Test that corrected manifest file is created."""
    output_dir = Path(__file__).parent.parent / 'output'
    assert (output_dir / 'corrected_manifest.yaml').exists()

def test_mismatch_report_exists():
    """Test that mismatch report file is created."""
    output_dir = Path(__file__).parent.parent / 'output'
    assert (output_dir / 'mismatch_report.json').exists()

def test_corrected_manifest_is_valid_yaml():
    """Test that corrected manifest is valid YAML."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'corrected_manifest.yaml') as f:
        docs = list(yaml.safe_load_all(f))
    assert len(docs) > 0
    assert all(doc is not None for doc in docs)

def test_mismatch_report_is_valid_json():
    """Test that mismatch report is valid JSON."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'mismatch_report.json') as f:
        report = json.load(f)
    assert isinstance(report, dict)
    assert 'summary' in report
    assert 'mismatches' in report

def test_report_has_summary_fields():
    """Test that report summary has required fields."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'mismatch_report.json') as f:
        report = json.load(f)

    summary = report['summary']
    assert 'total_services' in summary
    assert 'services_with_zero_endpoints' in summary
    assert 'total_mismatches' in summary
    assert 'configmap_reference_errors' in summary

    assert isinstance(summary['total_services'], int)
    assert isinstance(summary['services_with_zero_endpoints'], int)
    assert isinstance(summary['total_mismatches'], int)
    assert isinstance(summary['configmap_reference_errors'], int)

def test_report_mismatch_structure():
    """Test that each mismatch has required fields."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'mismatch_report.json') as f:
        report = json.load(f)

    for mismatch in report['mismatches']:
        assert 'service_name' in mismatch
        assert 'service_namespace' in mismatch
        assert 'mismatch_type' in mismatch
        assert 'field' in mismatch
        assert 'expected' in mismatch
        assert 'actual' in mismatch
        assert 'affected_pods' in mismatch
        assert 'zero_endpoints' in mismatch

        assert isinstance(mismatch['service_name'], str)
        assert isinstance(mismatch['mismatch_type'], str)
        assert isinstance(mismatch['affected_pods'], list)
        assert isinstance(mismatch['zero_endpoints'], bool)

def test_report_detects_zero_endpoints():
    """Test that report identifies services with zero endpoints."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'mismatch_report.json') as f:
        report = json.load(f)

    zero_endpoint_mismatches = [m for m in report['mismatches'] if m['zero_endpoints']]
    assert len(zero_endpoint_mismatches) > 0
    assert report['summary']['services_with_zero_endpoints'] == len(zero_endpoint_mismatches)

def test_corrected_manifest_has_services():
    """Test that corrected manifest contains Service resources."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'corrected_manifest.yaml') as f:
        docs = list(yaml.safe_load_all(f))

    services = [d for d in docs if d and d.get('kind') == 'Service']
    assert len(services) > 0

def test_corrected_manifest_has_pods():
    """Test that corrected manifest contains Pod resources."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'corrected_manifest.yaml') as f:
        docs = list(yaml.safe_load_all(f))

    pods = [d for d in docs if d and d.get('kind') == 'Pod']
    assert len(pods) > 0

def test_corrected_manifest_has_configmaps():
    """Test that corrected manifest contains ConfigMap resources."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'corrected_manifest.yaml') as f:
        docs = list(yaml.safe_load_all(f))

    configmaps = [d for d in docs if d and d.get('kind') == 'ConfigMap']
    assert len(configmaps) > 0

def test_service_has_selector():
    """Test that services in corrected manifest have selectors."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'corrected_manifest.yaml') as f:
        docs = list(yaml.safe_load_all(f))

    services = [d for d in docs if d and d.get('kind') == 'Service']
    for service in services:
        assert 'spec' in service
        assert 'selector' in service['spec']
        assert isinstance(service['spec']['selector'], dict)

def test_pod_has_labels():
    """Test that pods in corrected manifest have labels."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'corrected_manifest.yaml') as f:
        docs = list(yaml.safe_load_all(f))

    pods = [d for d in docs if d and d.get('kind') == 'Pod']
    for pod in pods:
        assert 'metadata' in pod
        assert 'labels' in pod['metadata']
        assert isinstance(pod['metadata']['labels'], dict)

def test_report_mismatch_count_matches_list():
    """Test that total_mismatches equals length of mismatches list."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'mismatch_report.json') as f:
        report = json.load(f)

    assert report['summary']['total_mismatches'] == len(report['mismatches'])

def test_service_names_in_report():
    """Test that service names in report are non-empty strings."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'mismatch_report.json') as f:
        report = json.load(f)

    for mismatch in report['mismatches']:
        assert len(mismatch['service_name']) > 0

def test_mismatch_types_are_valid():
    """Test that mismatch types are one of the expected values."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'mismatch_report.json') as f:
        report = json.load(f)

    valid_types = {'label_selector_mismatch', 'targetport_mismatch', 'configmap_reference_error'}
    for mismatch in report['mismatches']:
        assert mismatch['mismatch_type'] in valid_types

def test_corrected_manifest_preserves_document_count():
    """Test that corrected manifest has same number of documents as input."""
    input_file = Path(__file__).parent.parent / 'environment' / 'data' / 'manifest.yaml'
    output_dir = Path(__file__).parent.parent / 'output'

    with open(input_file) as f:
        input_docs = list(yaml.safe_load_all(f))

    with open(output_dir / 'corrected_manifest.yaml') as f:
        output_docs = list(yaml.safe_load_all(f))

    assert len(input_docs) == len(output_docs)

def test_corrected_manifest_preserves_pod_names():
    """Test that corrected manifest preserves pod names."""
    input_file = Path(__file__).parent.parent / 'environment' / 'data' / 'manifest.yaml'
    output_dir = Path(__file__).parent.parent / 'output'

    with open(input_file) as f:
        input_docs = list(yaml.safe_load_all(f))

    with open(output_dir / 'corrected_manifest.yaml') as f:
        output_docs = list(yaml.safe_load_all(f))

    input_pod_names = {d.get('metadata', {}).get('name') for d in input_docs if d and d.get('kind') == 'Pod'}
    output_pod_names = {d.get('metadata', {}).get('name') for d in output_docs if d and d.get('kind') == 'Pod'}

    assert input_pod_names == output_pod_names

def test_corrected_manifest_preserves_service_names():
    """Test that corrected manifest preserves service names."""
    input_file = Path(__file__).parent.parent / 'environment' / 'data' / 'manifest.yaml'
    output_dir = Path(__file__).parent.parent / 'output'

    with open(input_file) as f:
        input_docs = list(yaml.safe_load_all(f))

    with open(output_dir / 'corrected_manifest.yaml') as f:
        output_docs = list(yaml.safe_load_all(f))

    input_service_names = {d.get('metadata', {}).get('name') for d in input_docs if d and d.get('kind') == 'Service'}
    output_service_names = {d.get('metadata', {}).get('name') for d in output_docs if d and d.get('kind') == 'Service'}

    assert input_service_names == output_service_names

def test_report_summary_values_are_non_negative():
    """Test that all summary counts are non-negative."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'mismatch_report.json') as f:
        report = json.load(f)

    summary = report['summary']
    assert summary['total_services'] >= 0
    assert summary['services_with_zero_endpoints'] >= 0
    assert summary['total_mismatches'] >= 0
    assert summary['configmap_reference_errors'] >= 0

def test_zero_endpoints_count_not_exceeds_total_services():
    """Test that services with zero endpoints does not exceed total services."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'mismatch_report.json') as f:
        report = json.load(f)

    summary = report['summary']
    assert summary['services_with_zero_endpoints'] <= summary['total_services']
