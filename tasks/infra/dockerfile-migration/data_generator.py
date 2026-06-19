#!/usr/bin/env python3
"""Generate Dockerfile.legacy for the migration task."""
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

content = """FROM ubuntu:18.04

ENV APP_HOME=/app
ENV APP_ENV=production
ENV LOG_LEVEL=info
ENV DB_PORT=3306

RUN apt-get update && apt-get install -y \\
    python3.6 \\
    python3.6-dev \\
    libpython3.6 \\
    python-pip \\
    libssl1.0-dev \\
    libffi6 \\
    curl \\
    wget \\
    git

RUN apt-get install -y \\
    mysql-client-5.7 \\
    libmysqlclient20 \\
    openjdk-8-jdk \\
    openjdk-8-jre

RUN apt-get install -y \\
    build-essential \\
    ca-certificates \\
    tzdata

WORKDIR /app

COPY requirements.txt .
COPY src/ ./src/

EXPOSE 8080
EXPOSE 443

ENV JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64
ENV PATH=$JAVA_HOME/bin:$PATH

ENTRYPOINT ["/app/entrypoint.sh"]
"""

with open(_ENV_DATA / 'Dockerfile.legacy', 'w') as f:
    f.write(content)

print('Created: environment/data/Dockerfile.legacy')
