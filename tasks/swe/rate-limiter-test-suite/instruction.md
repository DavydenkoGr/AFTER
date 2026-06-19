# Rate Limiter Test Suite

## Problem Statement

You are given a `RateLimiter` class located in `environment/data/src/rate_limiter.py`. Your task is to write a comprehensive test suite in `solution.py` that verifies the correctness of this class.

The `RateLimiter(max_calls, period_seconds)` constructor creates a limiter that allows at most `max_calls` requests per `period_seconds` sliding window, tracked independently per client. It exposes a single method:

```
allow(client_id: str) -> bool
```

Returns `True` if the call is permitted, `False` if the client has exceeded its quota within the current window.

## Contract to Verify

Your test suite must verify all of the following behaviours:

1. **Basic allow**: The first `max_calls` calls from a client within the window are all allowed.
2. **Basic deny**: The `(max_calls + 1)`-th call within the window is denied.
3. **Per-client isolation**: Calls from one client do not affect the quota of a different client.
4. **Window reset**: After `period_seconds` have elapsed since the earliest call in the window, the client's quota resets and calls are allowed again.
5. **Boundary conditions**: Calls made exactly at the window boundary (not yet expired) are still denied; calls made just after the boundary are allowed.
6. **Various configurations**: The above behaviours hold for multiple `(max_calls, period_seconds)` combinations.

## Requirements

- The test file must be named `solution.py` and must be runnable with `pytest solution.py`.
- You must control time without sleeping — patch the time source used internally by `RateLimiter` so that you can advance the clock arbitrarily.
- Use fixtures to provide fresh limiter instances to each test.
- Use parametrize to cover at least three different `(max_calls, period_seconds)` configurations for the basic allow/deny behaviour.
- Each test function name must clearly describe the behaviour being verified.
- The test suite must contain at least 10 distinct test functions.

## Output

When `pytest solution.py` is run, all tests must pass. The test runner's exit code must be 0.

## Constraints

- `max_calls` is a positive integer (≥ 1).
- `period_seconds` is a positive number.
- `client_id` is a non-empty string.
- You may not modify `environment/data/src/rate_limiter.py`.
- Do not use real `time.sleep` in any test.
