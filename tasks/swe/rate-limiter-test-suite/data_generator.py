#!/usr/bin/env python3
"""Generate input files for the rate limiter test suite task.

Writes all generated files directly to environment/data/.
"""
import os
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

# Create src/ directory inside environment/data/
src_dir = _ENV_DATA / "src"
src_dir.mkdir(exist_ok=True)

rate_limiter_code = '''
import time
from collections import defaultdict, deque


class RateLimiter:
    """Sliding-window rate limiter, per client_id."""

    def __init__(self, max_calls: int, period_seconds: float):
        if max_calls < 1:
            raise ValueError("max_calls must be >= 1")
        if period_seconds <= 0:
            raise ValueError("period_seconds must be > 0")
        self.max_calls = max_calls
        self.period_seconds = period_seconds
        # maps client_id -> deque of call timestamps
        self._windows: dict[str, deque] = defaultdict(deque)

    def allow(self, client_id: str) -> bool:
        """Return True if the call is within quota, False otherwise."""
        now = time.monotonic()
        window = self._windows[client_id]
        cutoff = now - self.period_seconds
        # evict timestamps that have fallen outside the window
        while window and window[0] <= cutoff:
            window.popleft()
        if len(window) < self.max_calls:
            window.append(now)
            return True
        return False
'''

with open(src_dir / "rate_limiter.py", 'w') as f:
    f.write(rate_limiter_code)

# Also create src/__init__.py so it's importable as a package
with open(src_dir / "__init__.py", 'w') as f:
    f.write('')

print('Created: environment/data/src/rate_limiter.py')
print('Created: environment/data/src/__init__.py')
