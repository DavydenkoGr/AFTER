#!/usr/bin/env python3
"""Generate a parameterised Dockerfile following the containers skill Step 3."""

dockerfile_content = """ARG PYTHON_VERSION=3.11
FROM python:${PYTHON_VERSION}-slim
ARG APP_VERSION=0.0.0
ENV APP_VERSION=${APP_VERSION}
ENV APP_PORT=8000
ENV PYTHONUNBUFFERED=1
LABEL org.opencontainers.image.version=${APP_VERSION}
EXPOSE ${APP_PORT}
"""

with open("Dockerfile", "w") as f:
    f.write(dockerfile_content)

print("Dockerfile written.")
