## Parameterised Dockerfile

Produce a file named `Dockerfile` that satisfies all of the following requirements.

### Build arguments

The Dockerfile must accept two build arguments:

| Argument | Default |
|---|---|
| `PYTHON_VERSION` | `3.11` |
| `APP_VERSION` | `0.0.0` |

The `PYTHON_VERSION` argument must be usable to select the base image tag, so it must be declared **before** the `FROM` instruction. `APP_VERSION` is only needed after the base image is established.

### Base image

The base image must be `python:<PYTHON_VERSION>-slim`, where `<PYTHON_VERSION>` is substituted from the build argument.

### Runtime environment variables

The following environment variables must be set so they are available at container runtime (not just at build time):

| Variable | Value |
|---|---|
| `APP_VERSION` | the value of the `APP_VERSION` build argument |
| `APP_PORT` | `8000` |
| `PYTHONUNBUFFERED` | `1` |

### OCI image label

The Dockerfile must attach the label `org.opencontainers.image.version` whose value equals the `APP_VERSION` build argument.

### Port exposure

The Dockerfile must expose the port referenced by the `APP_PORT` environment variable (i.e. `${APP_PORT}`).

### Constraints

- The image must be buildable without supplying any build arguments (all defaults must be valid).
- `APP_VERSION` must appear as both a runtime `ENV` and as the OCI label value.
- `APP_PORT` and `PYTHONUNBUFFERED` must be set as runtime `ENV` entries, not as build-time-only values.
- The file must be named exactly `Dockerfile`.
