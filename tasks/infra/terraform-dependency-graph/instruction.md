# Terraform Module Dependency Graph Builder

## Problem Statement

You are given three CSV files describing a collection of Terraform modules, their declared input variables, and their output values. Your task is to:

1. Build a dependency graph by matching module outputs to module inputs (an input variable that references another module's output creates a directed dependency edge).
2. Validate that the resulting graph is a Directed Acyclic Graph (DAG) — abort with a non-zero exit code and a descriptive error message if a cycle is detected.
3. Compute a parallel execution plan using topological sort with deterministic tie-breaking (alphabetical by module name).
4. Write two output files: `dependency_graph.json` and `execution_plan.yml`.

## Input Files

### `environment/data/modules.csv`
Columns: `module_id`, `module_name`, `description`

Each row describes one Terraform module.

### `environment/data/module_inputs.csv`
Columns: `module_id`, `variable_name`, `source_ref`

Each row declares one input variable for a module. The `source_ref` column contains either:
- A string of the form `module.<other_module_name>.<output_name>` — indicating this input is fed by another module's output.
- Any other value (e.g. `var.*`, `local.*`, empty string) — indicating an external/root-level input with no inter-module dependency.

### `environment/data/module_outputs.csv`
Columns: `module_id`, `output_name`, `description`

Each row declares one output value exported by a module.

## Dependency Edge Rule

For each input row where `source_ref` matches the pattern `module.<X>.<Y>`:
- Find the module whose `module_name` equals `X`.
- Confirm that module exports an output named `Y`.
- If both conditions hold, add a directed edge: module `X` → current module (the current module depends on `X`).

Ignore `source_ref` values that do not match the pattern or where `X`/`Y` cannot be resolved.

## Output Files

### `dependency_graph.json`

A JSON object with the following top-level keys:

- `modules`: list of objects, one per module, sorted by `module_name`. Each object has:
  - `module_id`: string
  - `module_name`: string
  - `description`: string
  - `inputs`: list of `variable_name` strings (sorted alphabetically)
  - `outputs`: list of `output_name` strings (sorted alphabetically)
  - `depends_on`: list of `module_name` strings this module depends on (sorted alphabetically)

- `edges`: list of objects sorted by `[from, to]`, each with:
  - `from`: module_name of the dependency provider
  - `to`: module_name of the dependent module
  - `via`: list of strings describing the matched references, each formatted as `"<variable_name> <- module.<from_module>.<output_name>"` (sorted alphabetically within the list)

- `summary`: object with:
  - `total_modules`: integer
  - `total_edges`: integer
  - `total_inputs`: integer
  - `total_outputs`: integer

### `execution_plan.yml`

A YAML file with a single top-level key `stages`, whose value is a list of stage objects. Each stage object has:
- `stage`: integer (1-based)
- `modules`: list of module names that can be applied in parallel at this stage (sorted alphabetically)

Stages are computed by standard topological level assignment: a module is placed in the earliest stage where all its dependencies have been assigned to earlier stages. Modules with no dependencies go in stage 1.

## Constraints

- All output must be deterministic (alphabetical tie-breaking everywhere).
- If the dependency graph contains a cycle, print a diagnostic error message and exit with return code 1.
- The JSON must use 2-space indentation.
- The YAML must be valid and human-readable.
- Module names are unique across all modules.
- Output names are unique within a module.
