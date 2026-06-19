# Kafka Message Deserializer with Dead-Letter-Queue Router

## Problem Statement

You must build a message processing module and a comprehensive test suite for it.

### Module to implement: `myapp/processor.py`

Implement a function `process_message(raw_bytes: bytes) -> dict` that:

1. **Deserializes** the raw bytes as UTF-8 JSON.
2. **Validates** that the resulting object is a dict containing all of these required fields with the correct types:
   - `id`: must be an `int`
   - `topic`: must be a `str`
   - `payload`: must be a `str`
   - `timestamp`: must be a `float` or `int`
3. **Returns** the parsed dict on success.
4. **Routes failures** to a dead-letter queue: on any error (malformed JSON, missing field, wrong type), calls `dlq_sink.send(reason, raw_bytes)` where `reason` is a short string describing the failure, then returns `None`.

The module must import `dlq_sink` from `myapp.dlq_sink` (i.e. `from myapp import dlq_sink`). The `dlq_sink` module only needs to expose a `send(reason, raw_bytes)` function — you may stub it with a no-op implementation.

### Test suite to implement: `tests/test_processor.py`

Write a pytest suite in `tests/test_processor.py` that covers:

- A valid message returns the correct dict.
- Malformed JSON (not valid JSON at all) routes to the DLQ.
- A message that is valid JSON but not a dict (e.g. a list or a string) routes to the DLQ.
- Each required field, when missing, routes to the DLQ — parametrized over all four fields.
- Each required field, when present with the wrong type, routes to the DLQ — parametrized over all four fields.
- The DLQ `send` function is called exactly once per failure.
- The DLQ `send` function receives the original raw bytes as its second argument.
- On success, `dlq_sink.send` is **not** called.
- Multiple valid messages processed in sequence all return dicts without triggering the DLQ.

Mock the DLQ sink at its import boundary (i.e. patch `myapp.processor.dlq_sink.send`) so no real Kafka is touched.

### Output

The solution script (`solution.py`) must:
1. Create the package files (`myapp/__init__.py`, `myapp/dlq_sink.py`, `myapp/processor.py`) and the test file (`tests/__init__.py`, `tests/test_processor.py`).
2. Run `pytest tests/test_processor.py -v` and write the result to `pytest_result.txt`.
3. Write a summary JSON file `results.json` with keys `passed` (int), `failed` (int), and `total` (int) reflecting the pytest outcome.

## Constraints

- Required fields: exactly `id` (int), `topic` (str), `payload` (str), `timestamp` (float or int).
- `process_message` must return `None` (not raise) on all error paths.
- `dlq_sink.send` must be called with exactly two positional arguments: a string reason and the original `raw_bytes`.
- The test suite must contain at least 15 distinct test functions/parametrize rows.
- All tests must be deterministic and require no network access.

## Evaluation Output Contract

For benchmark verification, the textual result described above must be persisted as `pytest_result.txt`. The solution may also print the same text for interactive use, but pytest must verify the durable file artifact.
