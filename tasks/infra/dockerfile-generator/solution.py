#!/usr/bin/env python3
"""Generate a multi-stage Dockerfile and .dockerignore for a Python microservice."""

import pathlib

DOCKERFILE_CONTENT = """\
FROM python:3.11-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

FROM python:3.11-slim AS runtime
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/*.whl && rm -rf /wheels
COPY src/ ./src/
USER 1001
EXPOSE 8080
CMD ["python", "-m", "src.main"]
"""

DOCKERIGNORE_CONTENT = """\
.git
.venv
__pycache__
*.pyc
.env*
tests/
"""

def main():
    dockerfile_path = pathlib.Path('Dockerfile')
    dockerignore_path = pathlib.Path('.dockerignore')

    dockerfile_path.write_text(DOCKERFILE_CONTENT)
    print(f'Created: {dockerfile_path}')

    dockerignore_path.write_text(DOCKERIGNORE_CONTENT)
    print(f'Created: {dockerignore_path}')

if __name__ == '__main__':
    main()
