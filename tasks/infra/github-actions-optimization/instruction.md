# GitHub Actions CI Pipeline Optimization

Given a GitHub Actions workflow with 8 sequential jobs and a historical timing log,
you need to optimize the pipeline by parallelizing independent jobs and adding caching.

## Input data

- `environment/data/workflow.yml` — current workflow with 8 jobs running strictly
  sequentially (each one depends on the previous via `needs:`)
- `environment/data/timing_log.json` — average execution time measurements for each job
  (in minutes)

## Task

1. Analyze the dependencies between jobs:
   - Examine the `steps` of each job — what artifacts it creates and consumes
   - Determine which jobs actually depend on each other
   - Build a dependency graph

2. Optimize the workflow:
   - Remove redundant dependencies in `needs:`
   - Set `needs:` only where there is a real data dependency
   - Add pip dependency caching (actions/cache) to jobs that use pip
   - Remove duplicate `actions/checkout` steps if a job already receives artifacts

3. **Important:** the `integration-test` job reads an artifact created by the `build` job
   AND uses the migration result from the `setup-db` job. Both `build` and `setup-db`
   can run in parallel, but `integration-test` must depend on both.

4. Calculate the execution time improvement, considering that parallel jobs
   take as long as the slowest one among them.

## Output data

### `optimized_workflow.yml`

Optimized workflow (valid YAML). All 8 jobs must remain.

### `optimization_report.json`

```json
{
  "original_duration_minutes": 30,
  "optimized_duration_minutes": 20,
  "speedup_pct": 33.3,
  "changes": [
    {
      "job": "job_name",
      "change_type": "parallelized|cache_added|checkout_removed",
      "description": "description of the change"
    }
  ],
  "dependency_graph": {
    "lint": [],
    "typecheck": [],
    "integration-test": ["build", "setup-db"]
  }
}
```
