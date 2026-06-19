# Multi-Stage Dockerfile Generator

You are given a `environment/data/requirements.txt` file listing Python package dependencies. Your task is to produce two output files:

1. **`Dockerfile`** — a multi-stage build with exactly two `FROM` stages named `builder` and `runtime`.
2. **`.dockerignore`** — a build-context exclusion file.

## Dockerfile Requirements

### Stage 1: `builder`
- Base image: `python:3.11-slim`
- Working directory: `/build`
- Copy `environment/data/requirements.txt` into the stage
- Compile all requirements into wheel files stored at `/wheels`

### Stage 2: `runtime`
- Base image: `python:3.11-slim`
- Working directory: `/app`
- Copy the compiled wheels from the builder stage
- Install the wheels and immediately remove the `/wheels` directory in the **same `RUN` instruction** (single layer)
- Copy the application source from `src/` into `src/`
- Drop privileges by switching to user `1001`
- Set the `PYTHONUNBUFFERED` environment variable to `1`
- Expose port `8080`
- Set the default command to run `python -m src.main`

### Layer ordering constraint
Dependency installation must occur **before** copying application source code, so that editing source files does not invalidate the dependency-install cache layer.

## .dockerignore Requirements

Exclude at minimum the following patterns from the build context:
- `.git`
- `.venv`
- `__pycache__`
- `*.pyc`
- `.env` and any `.env`-prefixed files
- `tests/`

## Input

- `environment/data/requirements.txt` — may contain zero or more package lines.

## Output

- `Dockerfile`
- `.dockerignore`

## Constraints

- Exactly **two** `FROM` instructions in the Dockerfile
- The `builder` stage must use `pip wheel` to produce wheels at `/wheels`
- The `runtime` stage must install wheels with `--no-cache-dir` and delete `/wheels` in the same `RUN` command
- `USER 1001` must appear after the wheel-install `RUN` and before `EXPOSE`
- `EXPOSE` value must be `8080`
- `PYTHONUNBUFFERED=1` must be set via an `ENV` instruction in the runtime stage
- `COPY src/` must come after the wheel-install `RUN`
