import subprocess
import sys
import os
import yaml


def load_fixed():
    with open('output/docker-compose-fixed.yaml') as f:
        return yaml.safe_load(f) or {}


# --- Output file existence ---

def test_fixed_file_exists():
    assert os.path.isfile('output/docker-compose-fixed.yaml'), "docker-compose-fixed.yaml not created"


def test_validate_script_exists():
    assert os.path.isfile('output/validate.py'), "validate.py not created"


# --- YAML validity ---

def test_fixed_file_is_valid_yaml():
    data = load_fixed()
    assert isinstance(data, dict)


def test_fixed_file_has_services():
    data = load_fixed()
    assert 'services' in data
    assert len(data['services']) == 3


# --- Bug 1: top-level volumes ---

def test_top_level_volumes_key_exists():
    data = load_fixed()
    assert 'volumes' in data, "Top-level 'volumes' key missing"


def test_kafka_data_volume_declared():
    data = load_fixed()
    top_vols = data.get('volumes', {})
    assert 'kafka-data' in top_vols, "kafka-data not declared in top-level volumes"


def test_etl_data_volume_declared():
    data = load_fixed()
    top_vols = data.get('volumes', {})
    assert 'etl-data' in top_vols, "etl-data not declared in top-level volumes"


def test_all_named_volumes_declared():
    data = load_fixed()
    services = data.get('services', {})
    top_vols = data.get('volumes', {}) or {}
    for svc_name, svc in services.items():
        for vol in svc.get('volumes', []):
            if isinstance(vol, str):
                left = vol.split(':')[0]
                if not left.startswith('.') and not left.startswith('/'):
                    assert left in top_vols, (
                        f"Named volume '{left}' in service '{svc_name}' not in top-level volumes"
                    )


# --- Bug 2: depends_on condition ---

def test_etl_depends_on_kafka_service_healthy():
    data = load_fixed()
    etl = data['services']['etl']
    depends = etl.get('depends_on', {})
    assert isinstance(depends, dict), "depends_on should be dict form"
    assert 'kafka' in depends
    assert depends['kafka'].get('condition') == 'service_healthy'


def test_etl_depends_on_schema_registry_service_healthy():
    data = load_fixed()
    etl = data['services']['etl']
    depends = etl.get('depends_on', {})
    assert 'schema-registry' in depends
    assert depends['schema-registry'].get('condition') == 'service_healthy'


def test_schema_registry_depends_on_kafka_service_healthy():
    data = load_fixed()
    sr = data['services']['schema-registry']
    depends = sr.get('depends_on', {})
    assert isinstance(depends, dict)
    assert 'kafka' in depends
    assert depends['kafka'].get('condition') == 'service_healthy'


def test_no_depends_on_uses_service_started():
    data = load_fixed()
    services = data.get('services', {})
    for svc_name, svc in services.items():
        depends = svc.get('depends_on')
        if isinstance(depends, dict):
            for dep_name, dep_cfg in depends.items():
                cond = (dep_cfg or {}).get('condition', '')
                assert cond != 'service_started', (
                    f"Service '{svc_name}' -> '{dep_name}' still uses service_started"
                )


# --- Bug 3: no curl in alpine healthchecks ---

def test_schema_registry_healthcheck_no_curl():
    data = load_fixed()
    sr = data['services']['schema-registry']
    hc = sr.get('healthcheck', {})
    test_cmd = hc.get('test', [])
    if isinstance(test_cmd, list):
        assert 'curl' not in test_cmd, "schema-registry healthcheck still uses curl"
    elif isinstance(test_cmd, str):
        assert 'curl' not in test_cmd, "schema-registry healthcheck still uses curl"


def test_schema_registry_healthcheck_uses_alpine_compatible_tool():
    data = load_fixed()
    sr = data['services']['schema-registry']
    hc = sr.get('healthcheck', {})
    test_cmd = hc.get('test', [])
    cmd_str = ' '.join(test_cmd) if isinstance(test_cmd, list) else str(test_cmd)
    # Must use wget or nc (both available in alpine)
    assert 'wget' in cmd_str or 'nc' in cmd_str, (
        f"schema-registry healthcheck should use wget or nc, got: {cmd_str}"
    )


def test_no_service_has_curl_healthcheck():
    data = load_fixed()
    for svc_name, svc in data.get('services', {}).items():
        hc = svc.get('healthcheck', {})
        test_cmd = (hc or {}).get('test', [])
        if isinstance(test_cmd, list):
            assert 'curl' not in test_cmd, f"Service '{svc_name}' healthcheck uses curl"
        elif isinstance(test_cmd, str):
            assert 'curl' not in test_cmd, f"Service '{svc_name}' healthcheck uses curl"


# --- Bug 4: port mappings ---

def test_etl_port_mapping_correct():
    data = load_fixed()
    etl = data['services']['etl']
    ports = [str(p) for p in etl.get('ports', [])]
    assert '8080:8080' in ports, f"ETL ports should include 8080:8080, got {ports}"


def test_schema_registry_port_mapping_correct():
    data = load_fixed()
    sr = data['services']['schema-registry']
    ports = [str(p) for p in sr.get('ports', [])]
    assert '8081:8081' in ports, f"schema-registry ports should include 8081:8081, got {ports}"


def test_etl_port_not_swapped():
    data = load_fixed()
    etl = data['services']['etl']
    ports = [str(p) for p in etl.get('ports', [])]
    assert '9999:8080' not in ports, "ETL port mapping is still swapped (9999:8080)"


def test_schema_registry_port_not_wrong():
    data = load_fixed()
    sr = data['services']['schema-registry']
    ports = [str(p) for p in sr.get('ports', [])]
    assert '8081:9999' not in ports, "schema-registry port mapping is still wrong (8081:9999)"


# --- validate.py runs successfully ---

def test_validate_script_passes():
    result = subprocess.run(
        [sys.executable, 'validate.py'],
        capture_output=True, text=True, cwd='output'
    )
    assert result.returncode == 0, (
        f"validate.py exited with {result.returncode}:\n"
        f"stdout: {result.stdout}\nstderr: {result.stderr}"
    )


# --- Original services preserved ---

def test_kafka_service_preserved():
    data = load_fixed()
    assert 'kafka' in data['services']


def test_etl_service_preserved():
    data = load_fixed()
    assert 'etl' in data['services']


def test_schema_registry_service_preserved():
    data = load_fixed()
    assert 'schema-registry' in data['services']


def test_kafka_port_preserved():
    data = load_fixed()
    kafka = data['services']['kafka']
    ports = [str(p) for p in kafka.get('ports', [])]
    assert '9092:9092' in ports


def test_etl_environment_preserved():
    data = load_fixed()
    etl = data['services']['etl']
    env = etl.get('environment', {})
    assert 'KAFKA_BOOTSTRAP_SERVERS' in env
    assert 'DUCKDB_PATH' in env
