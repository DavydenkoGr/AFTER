# Validate a Docker Compose Configuration

Implement a Python script (`solution.py`) that defines and exercises a `validate_compose(compose_dict)` function. The function accepts a parsed compose configuration as a Python dictionary and returns a list of validation error strings. An empty list means the configuration is valid.

## Validation Rules

Your function must check the following conditions and collect all errors found:

1. **Healthcheck completeness**: Any service that declares a healthcheck block must include all four required keys within that block. If any of the four required keys are missing, add an error of the form:
   `"Service '<name>' healthcheck missing keys: <key1>, <key2>"` (keys listed in sorted order).

2. **Dependency health condition**: If a service declares that it depends on another service with a readiness condition requiring that dependency to be healthy, the dependency service must itself have a healthcheck block. If it does not, add an error:
   `"Service '<dep>' needs a healthcheck because '<name>' depends on it with service_healthy"`

3. **Named volume declarations**: Any named volume referenced inside a service's volume list (using the `name:path` short syntax or the long-form `source:` key) must appear in the top-level `volumes` block of the compose dict. Bind mounts (values starting with `.` or `/`) and anonymous volumes (no colon) are exempt. If a named volume is missing from the top-level declaration, add an error:
   `"Volume '<vol>' used by service '<name>' is not declared in top-level volumes"`

## What the script must do

- Define the `validate_compose(compose_dict)` function implementing the rules above.
- Run the function against **at least five distinct test cases** (a mix of valid and invalid configurations) and print the results to `validation_cases.txt` in the following format for each case:

```
Case <N>: <VALID or INVALID>
<error line 1>
<error line 2>
...
```

For valid cases print only the `Case <N>: VALID` line. For invalid cases print `Case <N>: INVALID` followed by each error on its own line.

## Constraints

- The function must return errors for **all** violations found, not just the first one.
- Error messages must match the exact formats specified above (including punctuation and spacing).
- The script must be runnable standalone with `python solution.py` and produce deterministic output.
- No external libraries beyond the Python standard library are needed.

## Evaluation Output Contract

For benchmark verification, the textual result described above must be persisted as `validation_cases.txt`. The solution may also print the same text for interactive use, but pytest must verify the durable file artifact.
