# Prometheus Alerting Rules Migration

## Problem Statement

You are given a Prometheus alerting rules file in legacy v1 YAML format. Your task is to migrate it to a validated v2 structure by:

1. Adding a mandatory `runbook_url` annotation to every alert rule.
2. Renaming deprecated label keys according to a fixed mapping.
3. Writing the migrated rules to a new output file.
4. Writing a rollback copy (backup) of the original file.

## Input

File: `environment/data/alerts/application.rules.yml`

This YAML file has the following top-level structure:

```
groups:
  - name: <group_name>
    rules:
      - alert: <AlertName>
        expr: <promql_expression>
        for: <duration>
        labels:
          <key>: <value>
          ...
        annotations:
          summary: <text>
          description: <text>
          ...
```

The file may contain multiple groups, each with multiple alert rules. Some alerts may have deprecated label keys that must be renamed.

## Deprecated Label Key Mapping

The following label keys are deprecated and must be renamed in every alert where they appear:

| Old Key | New Key |
|---|---|
| `severity_level` | `severity` |
| `team_owner` | `team` |
| `alert_class` | `category` |

## Output

### 1. Migrated Rules File

Write the migrated rules to: `alerts/application.rules.migrated.yml`

The migrated file must:
- Preserve the exact same YAML structure (groups, rules list).
- Preserve every alert's `alert` name, `expr`, and `for` duration exactly.
- Preserve all existing label key-value pairs, but with deprecated keys renamed per the mapping above.
- Preserve all existing annotation key-value pairs.
- Add a `runbook_url` annotation to every alert. The URL must follow this pattern:
  `https://runbooks.example.com/alerts/<AlertName>`
  where `<AlertName>` is the exact value of the `alert` field for that rule.

### 2. Rollback Backup File

Write a byte-for-byte copy of the original input file to: `alerts/application.rules.yml.bak`

This backup enables rollback to the original state.

## Constraints

- All alert names must be preserved exactly (case-sensitive).
- All `expr` values must be preserved exactly.
- All `for` durations must be preserved exactly.
- The `runbook_url` annotation must be present on every alert rule in the migrated file.
- No deprecated label keys (`severity_level`, `team_owner`, `alert_class`) may appear in the migrated file.
- The backup file must be loadable as valid YAML and must match the original file's content.
- If an alert already has a `runbook_url` annotation, replace it with the derived URL (do not keep the old value).
- Output files must be written to the `alerts/` directory.
