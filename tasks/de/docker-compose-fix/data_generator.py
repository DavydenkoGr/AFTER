#!/usr/bin/env python3
"""Generate docker-compose.yaml with four structural bugs."""
import yaml
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

compose = {
    'version': '3.8',
    'services': {
        'kafka': {
            'image': 'confluentinc/cp-kafka:7.4.0',
            'environment': {
                'KAFKA_BROKER_ID': 1,
                'KAFKA_ZOOKEEPER_CONNECT': 'zookeeper:2181',
                'KAFKA_ADVERTISED_LISTENERS': 'PLAINTEXT://kafka:9092',
                'KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR': 1,
            },
            'ports': ['9092:9092'],
            'volumes': ['kafka-data:/var/lib/kafka/data'],
            # Bug 1: kafka-data is referenced but NOT in top-level volumes
            'healthcheck': {
                'test': ['CMD', 'nc', '-z', 'localhost', '9092'],
                'interval': '10s',
                'timeout': '5s',
                'retries': 5,
            },
        },
        'schema-registry': {
            'image': 'confluentinc/cp-schema-registry:7.4.0-alpine',
            'environment': {
                'SCHEMA_REGISTRY_HOST_NAME': 'schema-registry',
                'SCHEMA_REGISTRY_KAFKASTORE_BOOTSTRAP_SERVERS': 'kafka:9092',
            },
            # Bug 4: ports are swapped — should be 8081:8081
            'ports': ['8081:9999'],
            'depends_on': {
                'kafka': {
                    # Bug 2: missing condition: service_healthy
                    'condition': 'service_started',
                },
            },
            # Bug 3: curl used in alpine image
            'healthcheck': {
                'test': ['CMD', 'curl', '-f', 'http://localhost:8081/subjects'],
                'interval': '15s',
                'timeout': '10s',
                'retries': 5,
            },
        },
        'etl': {
            'image': 'python:3.11-slim',
            'environment': {
                'KAFKA_BOOTSTRAP_SERVERS': 'kafka:9092',
                'SCHEMA_REGISTRY_URL': 'http://schema-registry:8081',
                'DUCKDB_PATH': '/data/etl.duckdb',
            },
            # Bug 4: ports are swapped — should be 8080:8080
            'ports': ['9999:8080'],
            'volumes': ['etl-data:/data'],
            # Bug 1: etl-data is also not in top-level volumes
            'depends_on': {
                'kafka': {
                    # Bug 2: missing condition: service_healthy
                    'condition': 'service_started',
                },
                'schema-registry': {
                    'condition': 'service_started',
                },
            },
            'healthcheck': {
                'test': ['CMD', 'python', '-c', 'import urllib.request; urllib.request.urlopen("http://localhost:8080/health")'],
                'interval': '20s',
                'timeout': '10s',
                'retries': 3,
            },
        },
    },
    # Bug 1: top-level volumes key is missing entirely
    # (intentionally omitted)
}

output_path = _ENV_DATA / 'docker-compose.yaml'
with open(output_path, 'w') as f:
    yaml.safe_dump(compose, f, default_flow_style=False, sort_keys=False)

print(f'Created: {output_path}')
