#!/usr/bin/env python3
import os
import yaml
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

alerts_dir = _ENV_DATA / "alerts"
alerts_dir.mkdir(exist_ok=True)

rules_content = {
    'groups': [
        {
            'name': 'application_alerts',
            'rules': [
                {
                    'alert': 'HighErrorRate',
                    'expr': 'rate(http_requests_total{status=~"5.."}[5m]) > 0.05',
                    'for': '10m',
                    'labels': {
                        'severity_level': 'critical',
                        'team_owner': 'backend',
                        'environment': 'production'
                    },
                    'annotations': {
                        'summary': 'High HTTP error rate detected',
                        'description': 'Error rate is above 5% for 10 minutes'
                    }
                },
                {
                    'alert': 'SlowResponseTime',
                    'expr': 'histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m])) > 2',
                    'for': '5m',
                    'labels': {
                        'severity_level': 'warning',
                        'alert_class': 'latency',
                        'environment': 'production'
                    },
                    'annotations': {
                        'summary': 'Slow response time detected',
                        'description': '99th percentile latency exceeds 2 seconds'
                    }
                },
                {
                    'alert': 'DatabaseConnectionPoolExhausted',
                    'expr': 'db_connection_pool_available / db_connection_pool_size < 0.1',
                    'for': '2m',
                    'labels': {
                        'team_owner': 'platform',
                        'alert_class': 'resource',
                        'severity_level': 'critical'
                    },
                    'annotations': {
                        'summary': 'Database connection pool nearly exhausted',
                        'description': 'Less than 10% of DB connections are available'
                    }
                },
                {
                    'alert': 'MemoryUsageHigh',
                    'expr': 'container_memory_usage_bytes / container_spec_memory_limit_bytes > 0.9',
                    'for': '15m',
                    'labels': {
                        'severity': 'warning',
                        'team': 'infra',
                        'environment': 'staging'
                    },
                    'annotations': {
                        'summary': 'Memory usage is high',
                        'description': 'Container memory usage exceeds 90% of limit',
                        'runbook_url': 'https://old-runbooks.example.com/memory'
                    }
                }
            ]
        },
        {
            'name': 'infrastructure_alerts',
            'rules': [
                {
                    'alert': 'DiskSpaceLow',
                    'expr': 'node_filesystem_avail_bytes / node_filesystem_size_bytes < 0.15',
                    'for': '30m',
                    'labels': {
                        'severity_level': 'warning',
                        'team_owner': 'ops',
                        'alert_class': 'storage'
                    },
                    'annotations': {
                        'summary': 'Disk space is running low',
                        'description': 'Less than 15% disk space remaining'
                    }
                },
                {
                    'alert': 'ServiceDown',
                    'expr': 'up == 0',
                    'for': '1m',
                    'labels': {
                        'severity_level': 'critical',
                        'team_owner': 'oncall'
                    },
                    'annotations': {
                        'summary': 'Service is down',
                        'description': 'Target {{ $labels.instance }} is unreachable'
                    }
                }
            ]
        }
    ]
}

output_path = alerts_dir / 'application.rules.yml'
with open(output_path, 'w') as f:
    yaml.dump(rules_content, f, default_flow_style=False, sort_keys=False, allow_unicode=True)

print(f'Created: {output_path}')
print('Input file contains:')
print(f'  - 2 groups')
print(f'  - 6 alert rules')
print(f'  - Deprecated labels: severity_level, team_owner, alert_class')
print(f'  - 1 alert with existing runbook_url (to be overwritten)')
