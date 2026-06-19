"""Behavioural tests for generated cross-validation harness artifacts."""
import math
import sys
import importlib.util
from pathlib import Path

import pytest


# ── Tests: generated files ────────────────────────────────────────────────────


def test_cv_harness_file_created():
    assert Path("output/cv_harness.py").exists(), "cv_harness.py was not created"


def test_tests_directory_created():
    assert Path("output/tests").is_dir(), "tests/ directory was not created"


def test_test_file_created():
    assert Path("output/tests/test_cv_harness.py").exists(), (
        "tests/test_cv_harness.py was not created"
    )


# ── Tests: cv_harness.py contract ─────────────────────────────────────────────

@pytest.fixture(scope="session")
def cv_harness():
    """Import cv_harness from the output directory."""
    spec = importlib.util.spec_from_file_location("cv_harness", "output/cv_harness.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["cv_harness"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_run_cv_returns_dict(cv_harness):
    import numpy as np
    from unittest.mock import MagicMock
    X = np.zeros((60, 2))
    y = np.array([0]*30 + [1]*30)
    mock = MagicMock()
    mock.predict_proba.return_value = np.column_stack(
        [np.zeros(20), np.full(20, 0.5)]
    )
    result = cv_harness.run_cv(mock, X, y, n_splits=3)
    assert isinstance(result, dict)


def test_run_cv_has_mean_auc_key(cv_harness):
    import numpy as np
    from unittest.mock import MagicMock
    X = np.zeros((60, 2))
    y = np.array([0]*30 + [1]*30)
    mock = MagicMock()
    def _proba(*a, **k):
        n = a[0].shape[0]
        return np.column_stack([np.zeros(n), np.full(n, 0.5)])
    mock.predict_proba.side_effect = _proba
    result = cv_harness.run_cv(mock, X, y, n_splits=3)
    assert "mean_auc" in result


def test_run_cv_has_std_auc_key(cv_harness):
    import numpy as np
    from unittest.mock import MagicMock
    X = np.zeros((60, 2))
    y = np.array([0]*30 + [1]*30)
    mock = MagicMock()
    def _proba(*a, **k):
        n = a[0].shape[0]
        return np.column_stack([np.zeros(n), np.full(n, 0.5)])
    mock.predict_proba.side_effect = _proba
    result = cv_harness.run_cv(mock, X, y, n_splits=3)
    assert "std_auc" in result


def test_run_cv_fit_called_n_splits_times(cv_harness):
    import numpy as np
    from unittest.mock import MagicMock
    n_splits = 4
    X = np.zeros((80, 2))
    y = np.array([0]*40 + [1]*40)
    mock = MagicMock()
    def _proba(*a, **k):
        n = a[0].shape[0]
        return np.column_stack([np.zeros(n), np.full(n, 0.5)])
    mock.predict_proba.side_effect = _proba
    cv_harness.run_cv(mock, X, y, n_splits=n_splits)
    assert mock.fit.call_count == n_splits


def test_run_cv_predict_proba_called_n_splits_times(cv_harness):
    import numpy as np
    from unittest.mock import MagicMock
    n_splits = 5
    X = np.zeros((100, 2))
    y = np.array([0]*50 + [1]*50)
    mock = MagicMock()
    def _proba(*a, **k):
        n = a[0].shape[0]
        return np.column_stack([np.zeros(n), np.full(n, 0.5)])
    mock.predict_proba.side_effect = _proba
    cv_harness.run_cv(mock, X, y, n_splits=n_splits)
    assert mock.predict_proba.call_count == n_splits


def test_run_cv_mean_auc_constant_predictions(cv_harness):
    import numpy as np
    from unittest.mock import MagicMock
    X = np.zeros((60, 2))
    y = np.array([0]*30 + [1]*30)
    mock = MagicMock()
    def _proba(*a, **k):
        n = a[0].shape[0]
        return np.column_stack([np.zeros(n), np.full(n, 0.5)])
    mock.predict_proba.side_effect = _proba
    result = cv_harness.run_cv(mock, X, y, n_splits=3)
    assert math.isclose(result["mean_auc"], 0.5, abs_tol=1e-9)


def test_run_cv_std_auc_zero_constant_predictions(cv_harness):
    import numpy as np
    from unittest.mock import MagicMock
    X = np.zeros((60, 2))
    y = np.array([0]*30 + [1]*30)
    mock = MagicMock()
    def _proba(*a, **k):
        n = a[0].shape[0]
        return np.column_stack([np.zeros(n), np.full(n, 0.5)])
    mock.predict_proba.side_effect = _proba
    result = cv_harness.run_cv(mock, X, y, n_splits=3)
    assert math.isclose(result["std_auc"], 0.0, abs_tol=1e-9)


def test_run_cv_runtime_error_propagates(cv_harness):
    import numpy as np
    from unittest.mock import MagicMock
    X = np.zeros((60, 2))
    y = np.array([0]*30 + [1]*30)
    mock = MagicMock()
    mock.fit.side_effect = RuntimeError("boom")
    with pytest.raises(RuntimeError, match="boom"):
        cv_harness.run_cv(mock, X, y, n_splits=3)


def test_run_cv_value_error_propagates(cv_harness):
    import numpy as np
    from unittest.mock import MagicMock
    X = np.zeros((60, 2))
    y = np.array([0]*30 + [1]*30)
    mock = MagicMock()
    mock.fit.side_effect = ValueError("bad")
    with pytest.raises(ValueError, match="bad"):
        cv_harness.run_cv(mock, X, y, n_splits=3)


# ── Tests: generated test file content (data-layer checks) ────────────────────

@pytest.fixture(scope="session")
def test_file_content():
    return Path("output/tests/test_cv_harness.py").read_text()


def test_generated_test_file_is_non_empty(test_file_content):
    assert len(test_file_content.strip()) > 0


def test_generated_test_file_has_enough_test_functions(test_file_content):
    """Count 'def test_' occurrences — must be at least 10."""
    count = test_file_content.count("def test_")
    assert count >= 10, f"Expected >= 10 test functions, found {count}"


def test_generated_tests_use_magicmock(test_file_content):
    """The test file must use MagicMock (checked at the file data layer)."""
    assert "MagicMock" in test_file_content


def test_generated_tests_check_fit_call_count(test_file_content):
    """The test file must assert on fit call count."""
    assert "fit" in test_file_content and "call_count" in test_file_content


def test_generated_tests_use_pytest_raises(test_file_content):
    """The test file must use pytest.raises for error propagation tests."""
    assert "pytest.raises" in test_file_content


def test_generated_tests_cover_runtime_error(test_file_content):
    """The test file must reference RuntimeError."""
    assert "RuntimeError" in test_file_content


def test_generated_tests_cover_value_error(test_file_content):
    """The test file must reference ValueError."""
    assert "ValueError" in test_file_content


def test_generated_tests_check_mean_auc(test_file_content):
    """The test file must reference mean_auc."""
    assert "mean_auc" in test_file_content


def test_generated_tests_check_std_auc(test_file_content):
    """The test file must reference std_auc."""
    assert "std_auc" in test_file_content
