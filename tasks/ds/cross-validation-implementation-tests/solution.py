"""solution.py — writes tests/test_cv_harness.py and runs pytest on it."""

import atexit as _sb_atexit
import sys as _sb_sys
from pathlib import Path as _sb_Path


class _SbBenchOutputTee:
    def __init__(self, *streams):
        self._streams = streams

    def write(self, data):
        for stream in self._streams:
            stream.write(data)
        return len(data)

    def flush(self):
        for stream in self._streams:
            stream.flush()

    @property
    def encoding(self):
        return getattr(_sb_sys.__stdout__, "encoding", "utf-8")


def _capture_output(artifact_name):
    output_dir = _sb_Path.cwd() if _sb_Path.cwd().name == "output" else _sb_Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    artifact = output_dir / artifact_name
    stream = artifact.open("w", encoding="utf-8")
    _sb_sys.stdout = _SbBenchOutputTee(_sb_sys.stdout, stream)
    _sb_atexit.register(stream.flush)


if __name__ == "__main__":
    _capture_output('pytest_result.txt')

import sys
import subprocess
import textwrap
from pathlib import Path

# ── 1. Write cv_harness.py ────────────────────────────────────────────────────
cv_harness_src = textwrap.dedent("""\
    # Cross-validation harness.
    import numpy as np
    from sklearn.model_selection import StratifiedKFold
    from sklearn.metrics import roc_auc_score


    def run_cv(estimator, X, y, n_splits):
        # Run stratified k-fold CV and return mean/std AUC.
        skf = StratifiedKFold(n_splits=n_splits, shuffle=False)
        aucs = []
        for train_idx, test_idx in skf.split(X, y):
            X_train, X_test = X[train_idx], X[test_idx]
            y_train, y_test = y[train_idx], y[test_idx]
            estimator.fit(X_train, y_train)   # may raise -- let it propagate
            proba = estimator.predict_proba(X_test)
            scores = proba[:, 1]
            auc = roc_auc_score(y_test, scores)
            aucs.append(auc)
        aucs = np.array(aucs)
        return {"mean_auc": float(aucs.mean()), "std_auc": float(aucs.std())}
""")

with open("cv_harness.py", "w") as fh:
    fh.write(cv_harness_src)

# ── 2. Write tests/test_cv_harness.py ────────────────────────────────────────
Path("tests").mkdir(exist_ok=True)

test_src = textwrap.dedent("""\
    # Tests for cv_harness.run_cv using mocked estimators.
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))

    import math
    import numpy as np
    import pytest
    from unittest.mock import MagicMock
    from cv_harness import run_cv


    # ── Shared helpers ────────────────────────────────────────────────────────

    def _make_data(n_samples=100, n_features=4, seed=42):
        rng = np.random.default_rng(seed)
        X = rng.standard_normal((n_samples, n_features))
        y = rng.integers(0, 2, size=n_samples)
        # Ensure both classes present
        y[:50] = 0
        y[50:] = 1
        return X, y


    def _constant_score_mock(score=0.5):
        mock = MagicMock()
        def _proba(*args, **kwargs):
            size = args[0].shape[0]
            arr = np.zeros((size, 2))
            arr[:, 1] = score
            return arr
        mock.predict_proba.side_effect = _proba
        return mock


    def _alternating_mock():
        mock = MagicMock()
        call_count = [0]
        def _proba(*args, **kwargs):
            size = args[0].shape[0]
            arr = np.zeros((size, 2))
            val = 0.9 if call_count[0] % 2 == 0 else 0.1
            arr[:, 1] = val
            call_count[0] += 1
            return arr
        mock.predict_proba.side_effect = _proba
        return mock


    # ── Tests ─────────────────────────────────────────────────────────────────

    def test_returned_dict_has_mean_auc_key():
        X, y = _make_data()
        mock = _constant_score_mock(0.5)
        result = run_cv(mock, X, y, n_splits=3)
        assert "mean_auc" in result


    def test_returned_dict_has_std_auc_key():
        X, y = _make_data()
        mock = _constant_score_mock(0.5)
        result = run_cv(mock, X, y, n_splits=3)
        assert "std_auc" in result


    def test_returned_dict_has_exactly_two_keys():
        X, y = _make_data()
        mock = _constant_score_mock(0.5)
        result = run_cv(mock, X, y, n_splits=3)
        assert set(result.keys()) == {"mean_auc", "std_auc"}


    def test_mean_auc_is_float():
        X, y = _make_data()
        mock = _constant_score_mock(0.5)
        result = run_cv(mock, X, y, n_splits=3)
        assert isinstance(result["mean_auc"], float)


    def test_std_auc_is_float():
        X, y = _make_data()
        mock = _constant_score_mock(0.5)
        result = run_cv(mock, X, y, n_splits=3)
        assert isinstance(result["std_auc"], float)


    def test_fit_called_exactly_n_splits_times_default():
        X, y = _make_data()
        mock = _constant_score_mock(0.5)
        n_splits = 4
        run_cv(mock, X, y, n_splits=n_splits)
        assert mock.fit.call_count == n_splits


    def test_predict_proba_called_exactly_n_splits_times():
        X, y = _make_data()
        mock = _constant_score_mock(0.5)
        n_splits = 4
        run_cv(mock, X, y, n_splits=n_splits)
        assert mock.predict_proba.call_count == n_splits


    @pytest.mark.parametrize("n_splits", [2, 3, 5])
    def test_fit_call_count_matches_n_splits(n_splits):
        X, y = _make_data(n_samples=100)
        mock = _constant_score_mock(0.5)
        run_cv(mock, X, y, n_splits=n_splits)
        assert mock.fit.call_count == n_splits


    def test_std_auc_is_zero_when_all_folds_same_score():
        # Constant predictions -> same AUC every fold -> std == 0.
        X, y = _make_data()
        mock = _constant_score_mock(0.5)
        result = run_cv(mock, X, y, n_splits=3)
        assert math.isclose(result["std_auc"], 0.0, abs_tol=1e-9)


    def test_mean_auc_value_constant_predictions():
        # Constant 0.5 score -> AUC = 0.5 every fold -> mean = 0.5.
        X, y = _make_data()
        mock = _constant_score_mock(0.5)
        result = run_cv(mock, X, y, n_splits=3)
        assert math.isclose(result["mean_auc"], 0.5, abs_tol=1e-9)


    def test_runtime_error_propagates_from_fit():
        X, y = _make_data()
        mock = MagicMock()
        mock.fit.side_effect = RuntimeError("training exploded")
        with pytest.raises(RuntimeError, match="training exploded"):
            run_cv(mock, X, y, n_splits=3)


    def test_value_error_propagates_from_fit():
        X, y = _make_data()
        mock = MagicMock()
        mock.fit.side_effect = ValueError("bad input")
        with pytest.raises(ValueError, match="bad input"):
            run_cv(mock, X, y, n_splits=3)


    def test_mean_auc_in_valid_range():
        # AUC must be between 0 and 1 inclusive.
        X, y = _make_data()
        mock = _constant_score_mock(0.7)
        result = run_cv(mock, X, y, n_splits=3)
        assert 0.0 <= result["mean_auc"] <= 1.0


    def test_std_auc_non_negative():
        X, y = _make_data()
        mock = _alternating_mock()
        result = run_cv(mock, X, y, n_splits=4)
        assert result["std_auc"] >= 0.0


    def test_fit_receives_correct_train_shapes():
        # fit() must be called with 2-D X_train and 1-D y_train.
        X, y = _make_data(n_samples=100, n_features=4)
        mock = _constant_score_mock(0.5)
        run_cv(mock, X, y, n_splits=5)
        for call in mock.fit.call_args_list:
            X_train_arg, y_train_arg = call.args
            assert X_train_arg.ndim == 2
            assert y_train_arg.ndim == 1
            assert X_train_arg.shape[0] == y_train_arg.shape[0]


    def test_predict_proba_receives_correct_test_shape():
        # predict_proba() must be called with 2-D X_test.
        X, y = _make_data(n_samples=100, n_features=4)
        mock = _constant_score_mock(0.5)
        run_cv(mock, X, y, n_splits=5)
        for call in mock.predict_proba.call_args_list:
            X_test_arg = call.args[0]
            assert X_test_arg.ndim == 2
            assert X_test_arg.shape[1] == 4


    def test_two_splits_produces_two_fold_aucs():
        # With n_splits=2, exactly 2 AUC values are averaged.
        X, y = _make_data()
        mock = _constant_score_mock(0.5)
        result = run_cv(mock, X, y, n_splits=2)
        assert mock.fit.call_count == 2
        assert mock.predict_proba.call_count == 2
        assert math.isclose(result["mean_auc"], 0.5, abs_tol=1e-9)
""")

with open("tests/test_cv_harness.py", "w") as fh:
    fh.write(test_src)

# ── 3. Run pytest ─────────────────────────────────────────────────────────────
result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_cv_harness.py", "-v"],
    capture_output=False,
)
sys.exit(result.returncode)
