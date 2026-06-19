"""Test suite for RateLimiter — solution.py.

Run with:  pytest solution.py
"""
import sys
import os
from pathlib import Path
import pytest
from unittest.mock import patch

# Make sure src/ is importable from environment/data/.
# __file__ resolves to <task_root>/solution.py, so environment/data/ is a sibling.
_TASK_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(_TASK_ROOT / "environment" / "data"))

from src.rate_limiter import RateLimiter


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def limiter_3_10():
    """A fresh RateLimiter allowing 3 calls per 10-second window."""
    return RateLimiter(max_calls=3, period_seconds=10)


@pytest.fixture
def limiter_1_5():
    """A fresh RateLimiter allowing 1 call per 5-second window."""
    return RateLimiter(max_calls=1, period_seconds=5)


@pytest.fixture
def limiter_5_60():
    """A fresh RateLimiter allowing 5 calls per 60-second window."""
    return RateLimiter(max_calls=5, period_seconds=60)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

class FakeClock:
    """A mutable monotonic clock for tests."""
    def __init__(self, start: float = 0.0):
        self.t = start

    def __call__(self) -> float:
        return self.t

    def advance(self, seconds: float) -> None:
        self.t += seconds


# ---------------------------------------------------------------------------
# Parametrized: basic allow / deny across multiple configurations
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("max_calls,period", [
    pytest.param(1, 5,  id="1-call-per-5s"),
    pytest.param(3, 10, id="3-calls-per-10s"),
    pytest.param(5, 60, id="5-calls-per-60s"),
])
def test_first_n_calls_are_allowed(max_calls, period):
    """The first max_calls calls within the window must all return True."""
    clock = FakeClock(1000.0)
    limiter = RateLimiter(max_calls=max_calls, period_seconds=period)
    with patch('src.rate_limiter.time.monotonic', clock):
        for i in range(max_calls):
            assert limiter.allow('alice') is True, (
                f"Call {i+1} of {max_calls} should be allowed"
            )


@pytest.mark.parametrize("max_calls,period", [
    pytest.param(1, 5,  id="1-call-per-5s"),
    pytest.param(3, 10, id="3-calls-per-10s"),
    pytest.param(5, 60, id="5-calls-per-60s"),
])
def test_call_beyond_quota_is_denied(max_calls, period):
    """The (max_calls+1)-th call within the window must return False."""
    clock = FakeClock(1000.0)
    limiter = RateLimiter(max_calls=max_calls, period_seconds=period)
    with patch('src.rate_limiter.time.monotonic', clock):
        for _ in range(max_calls):
            limiter.allow('bob')
        assert limiter.allow('bob') is False


@pytest.mark.parametrize("max_calls,period", [
    pytest.param(2, 10, id="2-calls-per-10s"),
    pytest.param(4, 30, id="4-calls-per-30s"),
    pytest.param(10, 1, id="10-calls-per-1s"),
])
def test_exactly_quota_calls_allowed_then_denied(max_calls, period):
    """Exactly max_calls are allowed; the very next call is denied."""
    clock = FakeClock(500.0)
    limiter = RateLimiter(max_calls=max_calls, period_seconds=period)
    results = []
    with patch('src.rate_limiter.time.monotonic', clock):
        for _ in range(max_calls + 1):
            results.append(limiter.allow('charlie'))
    assert results[:max_calls] == [True] * max_calls
    assert results[max_calls] is False


# ---------------------------------------------------------------------------
# Per-client isolation
# ---------------------------------------------------------------------------

def test_separate_clients_have_independent_quotas(limiter_3_10):
    """Exhausting one client's quota must not affect another client."""
    clock = FakeClock(0.0)
    with patch('src.rate_limiter.time.monotonic', clock):
        # Exhaust alice's quota
        for _ in range(3):
            limiter_3_10.allow('alice')
        assert limiter_3_10.allow('alice') is False
        # bob has not made any calls — all three should be allowed
        for i in range(3):
            assert limiter_3_10.allow('bob') is True, (
                f"bob's call {i+1} should be allowed"
            )


def test_many_clients_do_not_interfere(limiter_1_5):
    """Each of many clients gets its own independent 1-call window."""
    clock = FakeClock(100.0)
    clients = [f'client_{i}' for i in range(20)]
    with patch('src.rate_limiter.time.monotonic', clock):
        for cid in clients:
            assert limiter_1_5.allow(cid) is True
        # Second call for each client must be denied
        for cid in clients:
            assert limiter_1_5.allow(cid) is False


# ---------------------------------------------------------------------------
# Window reset logic
# ---------------------------------------------------------------------------

def test_window_resets_after_period_elapses(limiter_3_10):
    """After the window expires, the client's quota is fully restored."""
    clock = FakeClock(0.0)
    with patch('src.rate_limiter.time.monotonic', clock):
        # Exhaust quota at t=0
        for _ in range(3):
            limiter_3_10.allow('dave')
        assert limiter_3_10.allow('dave') is False

        # Advance past the 10-second window
        clock.advance(10.1)
        # All three slots should be available again
        for i in range(3):
            assert limiter_3_10.allow('dave') is True, (
                f"Post-reset call {i+1} should be allowed"
            )


def test_window_not_yet_expired_still_denies(limiter_3_10):
    """A call made just before the window expires must still be denied."""
    clock = FakeClock(0.0)
    with patch('src.rate_limiter.time.monotonic', clock):
        for _ in range(3):
            limiter_3_10.allow('eve')
        # Advance to just inside the window boundary
        clock.advance(9.99)
        assert limiter_3_10.allow('eve') is False


def test_partial_window_expiry_frees_only_expired_slots():
    """Only calls that have left the window free up slots."""
    clock = FakeClock(0.0)
    limiter = RateLimiter(max_calls=3, period_seconds=10)
    with patch('src.rate_limiter.time.monotonic', clock):
        # Two calls at t=0
        limiter.allow('frank')
        limiter.allow('frank')
        # One call at t=5
        clock.advance(5.0)
        limiter.allow('frank')  # window is now full (3 calls)
        assert limiter.allow('frank') is False

        # Advance to t=10.1: the two t=0 calls expire, the t=5 call stays
        clock.advance(5.1)
        # Now 2 slots free: two calls should succeed
        assert limiter.allow('frank') is True
        assert limiter.allow('frank') is True
        # Third call should be denied (window still has the t=5 call + 2 new)
        assert limiter.allow('frank') is False


def test_window_reset_allows_full_quota_again(limiter_1_5):
    """After full window expiry, the client can make max_calls again."""
    clock = FakeClock(0.0)
    with patch('src.rate_limiter.time.monotonic', clock):
        assert limiter_1_5.allow('grace') is True
        assert limiter_1_5.allow('grace') is False
        clock.advance(5.1)
        assert limiter_1_5.allow('grace') is True
        assert limiter_1_5.allow('grace') is False


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------

def test_max_calls_of_one_allows_exactly_one_then_denies():
    """A limiter with max_calls=1 allows the first call and denies the second."""
    clock = FakeClock(0.0)
    limiter = RateLimiter(max_calls=1, period_seconds=1)
    with patch('src.rate_limiter.time.monotonic', clock):
        assert limiter.allow('h') is True
        assert limiter.allow('h') is False


def test_allow_returns_bool_not_truthy():
    """allow() must return exactly True or False, not just a truthy/falsy value."""
    clock = FakeClock(0.0)
    limiter = RateLimiter(max_calls=2, period_seconds=5)
    with patch('src.rate_limiter.time.monotonic', clock):
        result_allowed = limiter.allow('ivan')
        limiter.allow('ivan')
        result_denied = limiter.allow('ivan')
    assert result_allowed is True
    assert result_denied is False


def test_large_max_calls_all_allowed_within_window():
    """All calls up to a large max_calls limit are allowed within the window."""
    clock = FakeClock(0.0)
    n = 100
    limiter = RateLimiter(max_calls=n, period_seconds=60)
    with patch('src.rate_limiter.time.monotonic', clock):
        results = [limiter.allow('judy') for _ in range(n)]
    assert all(results), "All 100 calls within quota should be allowed"


def test_deny_does_not_consume_a_slot():
    """A denied call must not consume a quota slot."""
    clock = FakeClock(0.0)
    limiter = RateLimiter(max_calls=2, period_seconds=10)
    with patch('src.rate_limiter.time.monotonic', clock):
        limiter.allow('kate')
        limiter.allow('kate')
        # These denials should not consume slots
        for _ in range(5):
            assert limiter.allow('kate') is False
        # After window resets, full quota is available (not negative)
        clock.advance(10.1)
        assert limiter.allow('kate') is True
        assert limiter.allow('kate') is True
        assert limiter.allow('kate') is False


def test_multiple_windows_in_sequence():
    """The limiter correctly handles multiple consecutive windows."""
    clock = FakeClock(0.0)
    limiter = RateLimiter(max_calls=2, period_seconds=5)
    with patch('src.rate_limiter.time.monotonic', clock):
        # Window 1
        assert limiter.allow('leo') is True
        assert limiter.allow('leo') is True
        assert limiter.allow('leo') is False
        # Window 2
        clock.advance(5.1)
        assert limiter.allow('leo') is True
        assert limiter.allow('leo') is True
        assert limiter.allow('leo') is False
        # Window 3
        clock.advance(5.1)
        assert limiter.allow('leo') is True
        assert limiter.allow('leo') is True
        assert limiter.allow('leo') is False


def test_different_clients_reset_independently():
    """Window resets for one client do not affect another client's window."""
    clock = FakeClock(0.0)
    limiter = RateLimiter(max_calls=2, period_seconds=10)
    with patch('src.rate_limiter.time.monotonic', clock):
        # Both clients exhaust quota at t=0
        limiter.allow('mia')
        limiter.allow('mia')
        limiter.allow('noah')
        limiter.allow('noah')

        # Advance past window — both should reset
        clock.advance(10.1)
        assert limiter.allow('mia') is True
        assert limiter.allow('noah') is True

        # Exhaust mia again but not noah
        limiter.allow('mia')
        assert limiter.allow('mia') is False
        # noah still has one slot left
        assert limiter.allow('noah') is True
        assert limiter.allow('noah') is False
