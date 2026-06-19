# Docker Base Image Migration

## Problem Statement

You are given a legacy Dockerfile (`environment/data/Dockerfile.legacy`) that uses Ubuntu 18.04 as its base image. Ubuntu 18.04 has reached end-of-life and must be migrated to Ubuntu 22.04. Some packages available in 18.04 have been renamed or replaced in 22.04.

Your task is to produce a migrated Dockerfile (`Dockerfile.migrated`) that targets Ubuntu 22.04 while preserving the same external interface and environment configuration.

## Input Format

`environment/data/Dockerfile.legacy` — a standard Dockerfile with the following instruction types:
- `FROM ubuntu:18.04` — the base image line
- `ENV` — environment variable declarations
- `EXPOSE` — port exposure declarations
- `RUN apt-get` — package installation commands
- `WORKDIR` — working directory declarations
- `COPY` — file copy instructions
- `ENTRYPOINT` — container entrypoint

## Package Name Mapping

The following packages have changed names between Ubuntu 18.04 and Ubuntu 22.04 and must be substituted:

| 18.04 package name | 22.04 replacement |
|---|---|
| `python3.6` | `python3` |
| `python3.6-dev` | `python3-dev` |
| `libpython3.6` | `libpython3` |
| `python-pip` | `python3-pip` |
| `libssl1.0-dev` | `libssl-dev` |
| `libffi6` | `libffi-dev` |
| `mysql-client-5.7` | `mysql-client` |
| `libmysqlclient20` | `libmysqlclient-dev` |
| `openjdk-8-jdk` | `openjdk-17-jdk` |
| `openjdk-8-jre` | `openjdk-17-jre` |

Any package name not in this mapping should be kept as-is.

## Output Format

Write `Dockerfile.migrated`. The migrated Dockerfile must:

1. Replace `FROM ubuntu:18.04` with `FROM ubuntu:22.04` as the first instruction.
2. Apply all package name substitutions from the mapping table above to every `RUN` instruction.
3. Preserve all `ENV`, `EXPOSE`, `WORKDIR`, `COPY`, and `ENTRYPOINT` instructions exactly as they appear in the source.
4. Maintain the same overall instruction ordering (non-package instructions stay in their original positions).

## Constraints

- The output file must be named exactly `Dockerfile.migrated`.
- The `FROM` line must be exactly `FROM ubuntu:22.04`.
- No deprecated package name from the mapping table may appear anywhere in the migrated Dockerfile.
- All `ENV` variable names and values from the legacy file must appear in the migrated file.
- All `EXPOSE` port numbers from the legacy file must appear in the migrated file.
- The `WORKDIR`, `COPY`, and `ENTRYPOINT` instructions must be preserved verbatim.
