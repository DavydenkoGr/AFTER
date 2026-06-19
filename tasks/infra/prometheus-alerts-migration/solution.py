import os
import shutil
import yaml

# Deprecated label key mapping (expand/contract pattern: rename before removing)
DEPRECATED_LABEL_MAP = {
    'severity_level': 'severity',
    'team_owner': 'team',
    'alert_class': 'category',
}

RUNBOOK_BASE_URL = 'https://runbooks.example.com/alerts/'

INPUT_FILE = '../environment/data/alerts/application.rules.yml'
OUTPUT_FILE = 'alerts/application.rules.migrated.yml'
BACKUP_FILE = 'alerts/application.rules.yml.bak'


def load_rules(path):
    """Parse the input rules YAML and inventory all alert names, expressions, labels, annotations."""
    with open(path, 'r') as f:
        return yaml.safe_load(f)


def migrate_labels(labels):
    """
    Rename deprecated label keys per the provided mapping.
    Expand/contract: add new key with old value, then remove old key.
    """
    if not labels:
        return labels
    migrated = {}
    for key, value in labels.items():
        new_key = DEPRECATED_LABEL_MAP.get(key, key)
        migrated[new_key] = value
    return migrated


def migrate_annotations(annotations, alert_name):
    """
    Add mandatory runbook_url annotation derived from alert name.
    If runbook_url already exists, overwrite it with the canonical URL.
    """
    if annotations is None:
        annotations = {}
    migrated = dict(annotations)
    # Always set/overwrite runbook_url with the derived canonical URL
    migrated['runbook_url'] = f'{RUNBOOK_BASE_URL}{alert_name}'
    return migrated


def migrate_rule(rule):
    """
    Migrate a single alert rule:
    - Preserve alert name, expr, and for duration exactly
    - Rename deprecated label keys
    - Add/overwrite runbook_url annotation
    """
    migrated = {}
    # Preserve invariants exactly
    migrated['alert'] = rule['alert']
    migrated['expr'] = rule['expr']
    migrated['for'] = rule['for']
    # Migrate labels: rename deprecated keys
    migrated['labels'] = migrate_labels(rule.get('labels', {}))
    # Migrate annotations: add runbook_url
    migrated['annotations'] = migrate_annotations(rule.get('annotations', {}), rule['alert'])
    return migrated


def migrate_rules(data):
    """
    Migrate the full rules structure:
    - Iterate over groups and rules
    - Apply per-rule migration
    - Return new structure preserving group names
    """
    migrated_data = {'groups': []}
    for group in data.get('groups', []):
        migrated_group = {
            'name': group['name'],
            'rules': [migrate_rule(rule) for rule in group.get('rules', [])]
        }
        migrated_data['groups'].append(migrated_group)
    return migrated_data


def validate_migration(original, migrated):
    """
    Validation step: confirm all invariants are preserved.
    - Alert names, expressions, and for durations are preserved exactly
    - runbook_url is present on every alert
    - Deprecated labels are absent
    """
    orig_rules = [r for g in original.get('groups', []) for r in g.get('rules', [])]
    mig_rules = [r for g in migrated.get('groups', []) for r in g.get('rules', [])]

    assert len(orig_rules) == len(mig_rules), (
        f"Rule count mismatch: {len(orig_rules)} original vs {len(mig_rules)} migrated"
    )

    for orig, mig in zip(orig_rules, mig_rules):
        # Invariant: alert name preserved
        assert orig['alert'] == mig['alert'], (
            f"Alert name changed: {orig['alert']} -> {mig['alert']}"
        )
        # Invariant: expr preserved
        assert orig['expr'] == mig['expr'], (
            f"Expr changed for {orig['alert']}"
        )
        # Invariant: for duration preserved
        assert orig['for'] == mig['for'], (
            f"For duration changed for {orig['alert']}"
        )
        # runbook_url must be present
        assert 'runbook_url' in mig.get('annotations', {}), (
            f"runbook_url missing from {mig['alert']}"
        )
        # runbook_url must follow the canonical pattern
        expected_url = f"{RUNBOOK_BASE_URL}{mig['alert']}"
        assert mig['annotations']['runbook_url'] == expected_url, (
            f"runbook_url incorrect for {mig['alert']}: {mig['annotations']['runbook_url']}"
        )
        # Deprecated labels must be absent
        for deprecated_key in DEPRECATED_LABEL_MAP:
            assert deprecated_key not in mig.get('labels', {}), (
                f"Deprecated label '{deprecated_key}' still present in {mig['alert']}"
            )

    print(f"Validation passed: {len(mig_rules)} rules migrated successfully.")


def write_rollback(input_path, backup_path):
    """Write a byte-for-byte copy of the original as the rollback backup."""
    os.makedirs(os.path.dirname(backup_path), exist_ok=True)
    shutil.copy2(input_path, backup_path)
    print(f"Rollback backup written: {backup_path}")


def write_migrated(migrated_data, output_path):
    """Serialize the migrated rules YAML and write to output file."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        yaml.dump(migrated_data, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
    print(f"Migrated rules written: {output_path}")


def main():
    # Step 1: Parse input and inventory source state
    print(f"Loading rules from: {INPUT_FILE}")
    original_data = load_rules(INPUT_FILE)

    orig_groups = original_data.get('groups', [])
    orig_rules = [r for g in orig_groups for r in g.get('rules', [])]
    print(f"Inventoried {len(orig_groups)} groups, {len(orig_rules)} alert rules.")

    # Step 2: Write rollback backup BEFORE any transformation (safe transition plan)
    write_rollback(INPUT_FILE, BACKUP_FILE)

    # Step 3: Apply migration (expand/contract pattern)
    migrated_data = migrate_rules(original_data)

    # Step 4: Validate migration preserves invariants
    validate_migration(original_data, migrated_data)

    # Step 5: Write migrated output
    write_migrated(migrated_data, OUTPUT_FILE)

    print("Migration complete.")


if __name__ == '__main__':
    main()
