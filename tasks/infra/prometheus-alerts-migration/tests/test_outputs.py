import os
import yaml
import shutil
import pytest


INPUT_FILE = 'environment/data/alerts/application.rules.yml'
OUTPUT_FILE = 'output/alerts/application.rules.migrated.yml'
BACKUP_FILE = 'output/alerts/application.rules.yml.bak'
RUNBOOK_BASE = 'https://runbooks.example.com/alerts/'
DEPRECATED_KEYS = {'severity_level', 'team_owner', 'alert_class'}


@pytest.fixture(scope='module')
def original_data():
    with open(INPUT_FILE, 'r') as f:
        return yaml.safe_load(f)


@pytest.fixture(scope='module')
def migrated_data():
    with open(OUTPUT_FILE, 'r') as f:
        return yaml.safe_load(f)


@pytest.fixture(scope='module')
def backup_data():
    with open(BACKUP_FILE, 'r') as f:
        return yaml.safe_load(f)


@pytest.fixture(scope='module')
def original_rules(original_data):
    return [r for g in original_data.get('groups', []) for r in g.get('rules', [])]


@pytest.fixture(scope='module')
def migrated_rules(migrated_data):
    return [r for g in migrated_data.get('groups', []) for r in g.get('rules', [])]


# --- File existence tests ---

def test_migrated_file_exists():
    assert os.path.isfile(OUTPUT_FILE), f"Migrated file not found: {OUTPUT_FILE}"


def test_backup_file_exists():
    assert os.path.isfile(BACKUP_FILE), f"Backup file not found: {BACKUP_FILE}"


# --- Backup/rollback tests ---

def test_backup_is_valid_yaml(backup_data):
    assert backup_data is not None
    assert 'groups' in backup_data


def test_backup_matches_original_content(original_data, backup_data):
    """Backup must be a byte-for-byte copy: parsed content must match original."""
    assert backup_data == original_data


def test_backup_has_same_rule_count(original_rules, backup_data):
    backup_rules = [r for g in backup_data.get('groups', []) for r in g.get('rules', [])]
    assert len(backup_rules) == len(original_rules)


# --- Structural preservation tests ---

def test_migrated_is_valid_yaml(migrated_data):
    assert migrated_data is not None
    assert 'groups' in migrated_data


def test_rule_count_preserved(original_rules, migrated_rules):
    assert len(migrated_rules) == len(original_rules)


def test_group_count_preserved(original_data, migrated_data):
    assert len(migrated_data['groups']) == len(original_data['groups'])


def test_group_names_preserved(original_data, migrated_data):
    orig_names = [g['name'] for g in original_data['groups']]
    mig_names = [g['name'] for g in migrated_data['groups']]
    assert orig_names == mig_names


# --- Invariant preservation tests ---

def test_alert_names_preserved(original_rules, migrated_rules):
    for orig, mig in zip(original_rules, migrated_rules):
        assert orig['alert'] == mig['alert'], (
            f"Alert name changed: {orig['alert']} -> {mig['alert']}"
        )


def test_expr_preserved(original_rules, migrated_rules):
    for orig, mig in zip(original_rules, migrated_rules):
        assert orig['expr'] == mig['expr'], (
            f"Expr changed for {orig['alert']}"
        )


def test_for_duration_preserved(original_rules, migrated_rules):
    for orig, mig in zip(original_rules, migrated_rules):
        assert orig['for'] == mig['for'], (
            f"For duration changed for {orig['alert']}"
        )


# --- runbook_url annotation tests ---

def test_runbook_url_present_on_all_alerts(migrated_rules):
    for rule in migrated_rules:
        annotations = rule.get('annotations', {})
        assert 'runbook_url' in annotations, (
            f"runbook_url missing from alert: {rule['alert']}"
        )


def test_runbook_url_correct_pattern(migrated_rules):
    for rule in migrated_rules:
        expected = f"{RUNBOOK_BASE}{rule['alert']}"
        actual = rule.get('annotations', {}).get('runbook_url', '')
        assert actual == expected, (
            f"runbook_url incorrect for {rule['alert']}: got {actual}, expected {expected}"
        )


def test_runbook_url_overwritten_for_existing(migrated_rules):
    """MemoryUsageHigh had an old runbook_url; it must be overwritten."""
    memory_rule = next((r for r in migrated_rules if r['alert'] == 'MemoryUsageHigh'), None)
    assert memory_rule is not None, "MemoryUsageHigh rule not found"
    expected = f"{RUNBOOK_BASE}MemoryUsageHigh"
    assert memory_rule['annotations']['runbook_url'] == expected


# --- Deprecated label key tests ---

def test_no_deprecated_labels_in_migrated(migrated_rules):
    for rule in migrated_rules:
        labels = rule.get('labels', {})
        for deprecated_key in DEPRECATED_KEYS:
            assert deprecated_key not in labels, (
                f"Deprecated label '{deprecated_key}' still present in {rule['alert']}"
            )


def test_severity_level_renamed_to_severity(migrated_rules):
    """Rules that had severity_level should now have severity."""
    # HighErrorRate had severity_level: critical
    high_error = next((r for r in migrated_rules if r['alert'] == 'HighErrorRate'), None)
    assert high_error is not None
    assert 'severity' in high_error['labels']
    assert high_error['labels']['severity'] == 'critical'


def test_team_owner_renamed_to_team(migrated_rules):
    """Rules that had team_owner should now have team."""
    # HighErrorRate had team_owner: backend
    high_error = next((r for r in migrated_rules if r['alert'] == 'HighErrorRate'), None)
    assert high_error is not None
    assert 'team' in high_error['labels']
    assert high_error['labels']['team'] == 'backend'


def test_alert_class_renamed_to_category(migrated_rules):
    """Rules that had alert_class should now have category."""
    # SlowResponseTime had alert_class: latency
    slow = next((r for r in migrated_rules if r['alert'] == 'SlowResponseTime'), None)
    assert slow is not None
    assert 'category' in slow['labels']
    assert slow['labels']['category'] == 'latency'


def test_non_deprecated_labels_preserved(migrated_rules):
    """Labels that are not deprecated must remain unchanged."""
    # HighErrorRate had environment: production (not deprecated)
    high_error = next((r for r in migrated_rules if r['alert'] == 'HighErrorRate'), None)
    assert high_error is not None
    assert high_error['labels'].get('environment') == 'production'


def test_already_correct_labels_unchanged(migrated_rules):
    """MemoryUsageHigh already used severity and team (not deprecated), must be unchanged."""
    memory_rule = next((r for r in migrated_rules if r['alert'] == 'MemoryUsageHigh'), None)
    assert memory_rule is not None
    assert memory_rule['labels'].get('severity') == 'warning'
    assert memory_rule['labels'].get('team') == 'infra'


def test_all_three_deprecated_keys_renamed_in_db_rule(migrated_rules):
    """DatabaseConnectionPoolExhausted had all three deprecated keys."""
    db_rule = next((r for r in migrated_rules if r['alert'] == 'DatabaseConnectionPoolExhausted'), None)
    assert db_rule is not None
    labels = db_rule['labels']
    assert 'severity' in labels
    assert 'team' in labels
    assert 'category' in labels
    for deprecated_key in DEPRECATED_KEYS:
        assert deprecated_key not in labels


def test_existing_annotations_preserved(migrated_rules):
    """Original annotations (summary, description) must still be present after migration."""
    for rule in migrated_rules:
        annotations = rule.get('annotations', {})
        assert 'summary' in annotations, f"summary missing from {rule['alert']}"
        assert 'description' in annotations, f"description missing from {rule['alert']}"


def test_disk_rule_has_all_renamed_labels(migrated_rules):
    """DiskSpaceLow had all three deprecated labels."""
    disk_rule = next((r for r in migrated_rules if r['alert'] == 'DiskSpaceLow'), None)
    assert disk_rule is not None
    labels = disk_rule['labels']
    assert labels.get('severity') == 'warning'
    assert labels.get('team') == 'ops'
    assert labels.get('category') == 'storage'
    for deprecated_key in DEPRECATED_KEYS:
        assert deprecated_key not in labels
