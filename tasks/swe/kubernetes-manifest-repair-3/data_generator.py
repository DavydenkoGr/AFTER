#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

import yaml
from pathlib import Path

data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

manifest = [
    {
        'apiVersion': 'v1',
        'kind': 'Service',
        'metadata': {
            'name': 'frontend-service',
            'namespace': 'default'
        },
        'spec': {
            'selector': {
                'app': 'frontend',
                'tier': 'web'
            },
            'ports': [
                {
                    'port': 80,
                    'targetPort': 8080
                }
            ]
        }
    },
    {
        'apiVersion': 'v1',
        'kind': 'Pod',
        'metadata': {
            'name': 'frontend-pod-1',
            'namespace': 'default',
            'labels': {
                'app': 'frontend',
                'tier': 'backend'
            }
        },
        'spec': {
            'containers': [
                {
                    'name': 'app',
                    'image': 'myapp:1.0',
                    'ports': [
                        {
                            'containerPort': 8080
                        }
                    ]
                }
            ]
        }
    },
    {
        'apiVersion': 'v1',
        'kind': 'Pod',
        'metadata': {
            'name': 'backend-pod-1',
            'namespace': 'default',
            'labels': {
                'app': 'backend',
                'tier': 'api'
            }
        },
        'spec': {
            'containers': [
                {
                    'name': 'api',
                    'image': 'api:2.0',
                    'ports': [
                        {
                            'containerPort': 3000
                        }
                    ]
                }
            ]
        }
    },
    {
        'apiVersion': 'v1',
        'kind': 'Service',
        'metadata': {
            'name': 'backend-service',
            'namespace': 'default'
        },
        'spec': {
            'selector': {
                'app': 'backend',
                'tier': 'api'
            },
            'ports': [
                {
                    'port': 3000,
                    'targetPort': 3000
                }
            ]
        }
    },
    {
        'apiVersion': 'v1',
        'kind': 'ConfigMap',
        'metadata': {
            'name': 'app-config',
            'namespace': 'default'
        },
        'data': {
            'database_url': 'postgres://localhost',
            'api_key': 'secret123'
        }
    },
    {
        'apiVersion': 'v1',
        'kind': 'Service',
        'metadata': {
            'name': 'orphan-service',
            'namespace': 'default'
        },
        'spec': {
            'selector': {
                'app': 'nonexistent',
                'tier': 'ghost'
            },
            'ports': [
                {
                    'port': 9000,
                    'targetPort': 9000
                }
            ]
        }
    },
    {
        'apiVersion': 'v1',
        'kind': 'Pod',
        'metadata': {
            'name': 'port-mismatch-pod',
            'namespace': 'default',
            'labels': {
                'app': 'porttest',
                'tier': 'test'
            }
        },
        'spec': {
            'containers': [
                {
                    'name': 'test',
                    'image': 'test:1.0',
                    'ports': [
                        {
                            'containerPort': 5000
                        }
                    ]
                }
            ]
        }
    },
    {
        'apiVersion': 'v1',
        'kind': 'Service',
        'metadata': {
            'name': 'porttest-service',
            'namespace': 'default'
        },
        'spec': {
            'selector': {
                'app': 'porttest',
                'tier': 'test'
            },
            'ports': [
                {
                    'port': 5000,
                    'targetPort': 6000
                }
            ]
        }
    }
]

with open(data_dir / 'manifest.yaml', 'w') as f:
    yaml.dump_all(manifest, f, default_flow_style=False, sort_keys=False, allow_unicode=True)

print(f'Created {data_dir / "manifest.yaml"}')


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
