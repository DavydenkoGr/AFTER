import json
import os
import sys
from pathlib import Path


def migrate_up(v1_dict: dict) -> dict:
    """Convert flat v1 config to nested v2 config grouped by domain prefix."""
    v2 = {}
    for key, value in v1_dict.items():
        if '.' not in key:
            raise ValueError(f"Key '{key}' does not contain a domain prefix (no dot found).")
        domain, setting = key.split('.', 1)
        if domain not in v2:
            v2[domain] = {}
        v2[domain][setting] = value
    return v2


def migrate_down(v2_dict: dict) -> dict:
    """Convert nested v2 config back to flat v1 config."""
    v1 = {}
    for domain, settings in v2_dict.items():
        if not isinstance(settings, dict):
            raise ValueError(f"Domain '{domain}' value is not a dict in v2 config.")
        for setting, value in settings.items():
            flat_key = f"{domain}.{setting}"
            v1[flat_key] = value
    return v1


def count_leaf_values(config: dict, is_v2: bool) -> int:
    """Count leaf values in either v1 (flat) or v2 (nested) config."""
    if is_v2:
        total = 0
        for domain_vals in config.values():
            if isinstance(domain_vals, dict):
                total += len(domain_vals)
        return total
    else:
        return len(config)


def validate_migration(source: dict, result: dict, direction: str) -> dict:
    """
    Validate a migration step.
    direction: 'up' (v1->v2) or 'down' (v2->v1)
    Returns a report dict with status, counts, and optional error.
    """
    report = {}

    if direction == 'up':
        source_count = count_leaf_values(source, is_v2=False)
        result_count = count_leaf_values(result, is_v2=True)

        # Verify all source keys appear in result
        for flat_key, value in source.items():
            domain, setting = flat_key.split('.', 1)
            if domain not in result:
                return {
                    "status": "error",
                    "source_key_count": source_count,
                    "result_key_count": result_count,
                    "error": f"Domain '{domain}' missing in v2 result."
                }
            if setting not in result[domain]:
                return {
                    "status": "error",
                    "source_key_count": source_count,
                    "result_key_count": result_count,
                    "error": f"Setting '{setting}' missing in domain '{domain}' in v2 result."
                }
            if result[domain][setting] != value:
                return {
                    "status": "error",
                    "source_key_count": source_count,
                    "result_key_count": result_count,
                    "error": f"Value mismatch for '{flat_key}': expected {value!r}, got {result[domain][setting]!r}."
                }

        if source_count != result_count:
            return {
                "status": "error",
                "source_key_count": source_count,
                "result_key_count": result_count,
                "error": f"Key count mismatch: source has {source_count}, result has {result_count}."
            }

        domains = sorted(result.keys())
        report = {
            "status": "ok",
            "source_key_count": source_count,
            "result_key_count": result_count,
            "domains": domains
        }

    elif direction == 'down':
        source_count = count_leaf_values(source, is_v2=True)
        result_count = count_leaf_values(result, is_v2=False)

        # Verify all source keys appear in result
        for domain, settings in source.items():
            for setting, value in settings.items():
                flat_key = f"{domain}.{setting}"
                if flat_key not in result:
                    return {
                        "status": "error",
                        "source_key_count": source_count,
                        "result_key_count": result_count,
                        "error": f"Key '{flat_key}' missing in v1 result."
                    }
                if result[flat_key] != value:
                    return {
                        "status": "error",
                        "source_key_count": source_count,
                        "result_key_count": result_count,
                        "error": f"Value mismatch for '{flat_key}': expected {value!r}, got {result[flat_key]!r}."
                    }

        if source_count != result_count:
            return {
                "status": "error",
                "source_key_count": source_count,
                "result_key_count": result_count,
                "error": f"Key count mismatch: source has {source_count}, result has {result_count}."
            }

        report = {
            "status": "ok",
            "source_key_count": source_count,
            "result_key_count": result_count
        }

    else:
        raise ValueError(f"Unknown direction: {direction}")

    return report


def write_json_atomic(path: str, data: dict):
    """Write JSON with 2-space indent and sorted keys."""
    tmp_path = path + ".tmp"
    with open(tmp_path, 'w') as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write('\n')
    os.replace(tmp_path, path)


def migrate_file(v1_path: str):
    """
    Main migration entry point.
    Reads v1 config, migrates up to v2, migrates down back to v1,
    validates both steps, and writes output files.
    """
    # --- Inventory source state ---
    with open(v1_path, 'r') as f:
        v1_data = json.load(f)

    # --- Migrate up: v1 -> v2 ---
    v2_data = migrate_up(v1_data)

    # --- Validate up migration ---
    up_report = validate_migration(v1_data, v2_data, direction='up')

    # --- Migrate down: v2 -> v1 ---
    v1_restored = migrate_down(v2_data)

    # --- Validate down migration ---
    down_report = validate_migration(v2_data, v1_restored, direction='down')

    # --- Check round-trip validity ---
    roundtrip_valid = (v1_data == v1_restored)

    # --- Build migration report ---
    migration_report = {
        "up": up_report,
        "down": down_report,
        "roundtrip_valid": roundtrip_valid
    }

    # --- Write outputs atomically ---
    # Only write v2 if up migration succeeded
    if up_report["status"] == "ok":
        write_json_atomic("v2_config.json", v2_data)

    # Only write restored v1 if down migration succeeded
    if down_report["status"] == "ok":
        write_json_atomic("v1_restored.json", v1_restored)

    # Always write the report
    write_json_atomic("migration_report.json", migration_report)

    return migration_report


if __name__ == '__main__':
    report = migrate_file("../environment/data/v1_config.json")
    print(json.dumps(report, indent=2, sort_keys=True))
