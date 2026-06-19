#!/usr/bin/env python3
"""Generate input files for the multi-stage Dockerfile task."""
import os
from pathlib import Path

_ENV_DATA = Path("environment/data")
_ENV_DATA.mkdir(parents=True, exist_ok=True)

requirements = """flask==3.0.0
gunicorn==21.2.0
requests==2.31.0
"""

with open(_ENV_DATA / 'requirements.txt', 'w') as f:
    f.write(requirements)

print('Created: environment/data/requirements.txt')
