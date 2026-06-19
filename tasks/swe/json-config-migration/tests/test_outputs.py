import json
from pathlib import Path


# ── Output file existence ──────────────────────────────────────────────────

def test_v2_config_exists():
    assert Path('output/v2_config.json').exists(), "v2_config.json was not created"


def test_v1_restored_exists():
    assert Path('output/v1_restored.json').exists(), "v1_restored.json was not created"


def test_migration_report_exists():
    assert Path('output/migration_report.json').exists(), "migration_report.json was not created"


# ── v2_config.json structure ───────────────────────────────────────────────

def test_v2_is_nested():
    with open('output/v2_config.json') as f:
        v2 = json.load(f)
    # All top-level values must be dicts (domain groups)
    for domain, settings in v2.items():
        assert isinstance(settings, dict), f"Domain '{domain}' value is not a dict"


def test_v2_has_expected_domains():
    with open('output/v2_config.json') as f:
        v2 = json.load(f)
    domains = set(v2.keys())
    # Generated config has: database, cache, logging, server
    assert 'database' in domains
    assert 'cache' in domains
    assert 'logging' in domains
    assert 'server' in domains


def test_v2_database_settings():
    with open('output/v2_config.json') as f:
        v2 = json.load(f)
    db = v2['database']
    assert db['host'] == 'localhost'
    assert db['port'] == 5432
    assert db['name'] == 'appdb'
    assert db['user'] == 'admin'
    assert db['password'] == 's3cr3t'
    assert db['ssl'] is True


def test_v2_cache_settings():
    with open('output/v2_config.json') as f:
        v2 = json.load(f)
    cache = v2['cache']
    assert cache['ttl'] == 300
    assert cache['max_size'] == 1024
    assert cache['enabled'] is True


def test_v2_logging_settings():
    with open('output/v2_config.json') as f:
        v2 = json.load(f)
    log = v2['logging']
    assert log['level'] == 'INFO'
    assert log['file'] == '/var/log/app.log'
    assert log['rotate'] is False


def test_v2_server_settings():
    with open('output/v2_config.json') as f:
        v2 = json.load(f)
    srv = v2['server']
    assert srv['host'] == '0.0.0.0'
    assert srv['port'] == 8080
    assert srv['workers'] == 4
    assert srv['timeout'] == 30.5


def test_v2_no_flat_keys():
    """v2 must not contain any dot-separated flat keys at top level."""
    with open('output/v2_config.json') as f:
        v2 = json.load(f)
    for key in v2.keys():
        assert '.' not in key, f"v2 top-level key '{key}' contains a dot (not grouped)"


# ── v1_restored.json correctness ───────────────────────────────────────────

def test_v1_restored_matches_original():
    with open('environment/data/v1_config.json') as f:
        original = json.load(f)
    with open('output/v1_restored.json') as f:
        restored = json.load(f)
    assert original == restored, "Restored v1 does not match original v1"


def test_v1_restored_key_count():
    with open('environment/data/v1_config.json') as f:
        original = json.load(f)
    with open('output/v1_restored.json') as f:
        restored = json.load(f)
    assert len(original) == len(restored)


def test_v1_restored_all_keys_present():
    with open('environment/data/v1_config.json') as f:
        original = json.load(f)
    with open('output/v1_restored.json') as f:
        restored = json.load(f)
    for key in original:
        assert key in restored, f"Key '{key}' missing from restored v1"


def test_v1_restored_values_exact():
    with open('environment/data/v1_config.json') as f:
        original = json.load(f)
    with open('output/v1_restored.json') as f:
        restored = json.load(f)
    for key, value in original.items():
        assert restored[key] == value, f"Value mismatch for '{key}'"
        assert type(restored[key]) == type(value), (
            f"Type mismatch for '{key}': expected {type(value)}, got {type(restored[key])}"
        )


def test_v1_restored_flat_structure():
    """v1_restored must be flat (all values are non-dict)."""
    with open('output/v1_restored.json') as f:
        restored = json.load(f)
    for key, value in restored.items():
        assert not isinstance(value, dict), f"Key '{key}' has a dict value in restored v1"
        assert '.' in key, f"Key '{key}' has no dot separator in restored v1"


# ── migration_report.json correctness ─────────────────────────────────────

def test_report_structure():
    with open('output/migration_report.json') as f:
        report = json.load(f)
    assert 'up' in report
    assert 'down' in report
    assert 'roundtrip_valid' in report


def test_report_up_status_ok():
    with open('output/migration_report.json') as f:
        report = json.load(f)
    assert report['up']['status'] == 'ok'


def test_report_down_status_ok():
    with open('output/migration_report.json') as f:
        report = json.load(f)
    assert report['down']['status'] == 'ok'


def test_report_roundtrip_valid():
    with open('output/migration_report.json') as f:
        report = json.load(f)
    assert report['roundtrip_valid'] is True


def test_report_up_key_counts():
    with open('environment/data/v1_config.json') as f:
        v1 = json.load(f)
    with open('output/migration_report.json') as f:
        report = json.load(f)
    assert report['up']['source_key_count'] == len(v1)
    assert report['up']['result_key_count'] == len(v1)


def test_report_down_key_counts():
    with open('environment/data/v1_config.json') as f:
        v1 = json.load(f)
    with open('output/migration_report.json') as f:
        report = json.load(f)
    assert report['down']['source_key_count'] == len(v1)
    assert report['down']['result_key_count'] == len(v1)


def test_report_domains_sorted():
    with open('output/migration_report.json') as f:
        report = json.load(f)
    domains = report['up']['domains']
    assert domains == sorted(domains), "Domains list is not sorted"


def test_report_domains_match_v2():
    with open('output/v2_config.json') as f:
        v2 = json.load(f)
    with open('output/migration_report.json') as f:
        report = json.load(f)
    assert set(report['up']['domains']) == set(v2.keys())


# ── JSON formatting ────────────────────────────────────────────────────────

def test_v2_json_sorted_keys():
    """v2_config.json top-level keys must be sorted."""
    with open('output/v2_config.json') as f:
        raw = f.read()
    v2 = json.loads(raw)
    keys = list(v2.keys())
    assert keys == sorted(keys), "v2_config.json top-level keys are not sorted"


def test_v1_restored_json_sorted_keys():
    """v1_restored.json keys must be sorted."""
    with open('output/v1_restored.json') as f:
        raw = f.read()
    v1 = json.loads(raw)
    keys = list(v1.keys())
    assert keys == sorted(keys), "v1_restored.json keys are not sorted"


def test_migration_report_contains_required_keys():
    """The migration report artifact should contain the expected JSON keys."""
    with open('output/migration_report.json') as f:
        parsed = json.load(f)
    assert 'up' in parsed
    assert 'down' in parsed
    assert 'roundtrip_valid' in parsed


# ── Total key count constraint ─────────────────────────────────────────────

def test_at_least_12_keys_in_v1():
    with open('environment/data/v1_config.json') as f:
        v1 = json.load(f)
    assert len(v1) >= 12, f"Expected at least 12 keys, got {len(v1)}"


def test_at_least_3_domains_in_v2():
    with open('output/v2_config.json') as f:
        v2 = json.load(f)
    assert len(v2) >= 3, f"Expected at least 3 domains, got {len(v2)}"
