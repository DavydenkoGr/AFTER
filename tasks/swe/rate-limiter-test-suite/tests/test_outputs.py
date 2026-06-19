"""Artifact-based checks for the submitted RateLimiter pytest suite."""

import ast
import re
from pathlib import Path

TASK_ROOT = Path(__file__).resolve().parents[1]
SOLUTION_TEST_SUITE = TASK_ROOT / "solution.py"
RATE_LIMITER_SOURCE = TASK_ROOT / "environment/data/src/rate_limiter.py"


def suite_text() -> str:
    return SOLUTION_TEST_SUITE.read_text(encoding="utf-8")


def parsed_suite() -> ast.Module:
    return ast.parse(suite_text())


def test_required_files_exist():
    assert SOLUTION_TEST_SUITE.exists()
    assert RATE_LIMITER_SOURCE.exists()


def test_suite_defines_at_least_ten_pytest_tests():
    test_names = [node.name for node in parsed_suite().body if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")]
    assert len(test_names) >= 10
    assert len(test_names) == len(set(test_names))


def test_suite_covers_required_behaviour_names():
    names = "\n".join(node.name for node in parsed_suite().body if isinstance(node, ast.FunctionDef))
    for token in ["allowed", "denied", "client", "window", "quota"]:
        assert token in names
    assert "expired" in names or "boundary" in names


def test_suite_uses_pytest_parametrize_and_fixtures():
    text = suite_text()
    assert "pytest.mark.parametrize" in text
    assert "@pytest.fixture" in text


def test_suite_controls_time_without_sleeping():
    text = suite_text()
    assert "patch('src.rate_limiter.time.monotonic'" in text or 'patch("src.rate_limiter.time.monotonic"' in text
    assert "time.sleep" not in text
    assert re.search(r"class\s+FakeClock\b", text)


def test_suite_imports_rate_limiter_from_fixture_source():
    text = suite_text()
    assert "from src.rate_limiter import RateLimiter" in text
    assert "environment" in text and "data" in text


def test_input_rate_limiter_exposes_expected_api():
    source = RATE_LIMITER_SOURCE.read_text(encoding="utf-8")
    assert "class RateLimiter" in source
    assert "def allow" in source
    assert "time.monotonic" in source
