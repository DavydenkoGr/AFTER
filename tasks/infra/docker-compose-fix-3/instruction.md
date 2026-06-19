# Fixing Docker Compose for an ML Stack

The file `environment/data/docker-compose.yml` describes an ML stack of 4 services:
**jupyter**, **mlflow**, **postgres**, **redis**. The configuration contains 4 errors
that will prevent the stack from starting correctly.

## Task

Find and fix all 4 errors:

1. **Port conflict** — two services map different container ports
   to the same host port.

2. **Missing healthcheck** — one of the services is declared as a dependency
   with `condition: service_healthy`, but it has no `healthcheck` defined.

3. **Incorrect volume mount syntax** — in one of the services, the volume mount path
   is written without a separator between the host and container parts.

4. **Missing restart policy** — one of the services has a comment indicating
   that a `restart: unless-stopped` policy is needed, but it has not been added.

## What to do

1. Examine the file `environment/data/docker-compose.yml`.
2. Write the fixed version to `docker-compose-fixed.yml`.
3. Write a diagnostic report to `diagnosis.json` in the following format:

```json
{
  "n_issues": 4,
  "issues": [
    {
      "service": "service name",
      "problem": "description of the problem",
      "fix": "description of the fix"
    }
  ]
}
```

## Input data

- `environment/data/docker-compose.yml`

## Output data

- `docker-compose-fixed.yml` — fixed configuration
- `diagnosis.json` — report on the found issues
