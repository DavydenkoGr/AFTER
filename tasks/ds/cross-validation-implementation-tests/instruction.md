# Cross-Validation Harness: Implementation and Tests

## Problem Statement

You must deliver **two files**:

1. **`cv_harness.py`** — a module implementing a cross-validation harness.
2. **`solution.py`** — a script that writes a comprehensive test suite for `cv_harness.py` to `tests/test_cv_harness.py`, then runs it with `pytest` and writes the results to `pytest_result.txt`.

---

## `cv_harness.py` Contract

Implement a single public function:

```
run_cv(estimator, X, y, n_splits) -> dict
```

**Behaviour:**

- Performs stratified k-fold cross-validation with `n_splits` folds on the arrays `X` (2-D, shape `[n_samples, n_features]`) and `y` (1-D, shape `[n_samples]`, binary labels 0/1).
- For each fold:
  - Calls `estimator.fit(X_train, y_train)`.
  - Calls `estimator.predict_proba(X_test)` and takes column index 1 as the positive-class probability scores.
  - Computes the ROC-AUC score for that fold using `sklearn.metrics.roc_auc_score`.
- Returns a dictionary with exactly two keys:
  - `"mean_auc"` — the arithmetic mean of per-fold AUC scores (Python `float`).
  - `"std_auc"` — the standard deviation of per-fold AUC scores (Python `float`).
- If `estimator.fit(...)` raises any exception, that exception must propagate out of `run_cv` unchanged.

**Constraints:**
- Use `sklearn.model_selection.StratifiedKFold` for splitting.
- `n_splits` is a positive integer ≥ 2.
- `X` and `y` are NumPy arrays.

---

## `solution.py` Contract

`solution.py` must:

1. Create the directory `tests/` (if it does not exist) and write a pytest test file to `tests/test_cv_harness.py`.
2. The generated test file must contain **at least 10 distinct test functions** covering:
   - Successful CV run: returned dict has keys `"mean_auc"` and `"std_auc"`.
   - Correct fold count: the estimator's `fit` method is called exactly `n_splits` times.
   - Correct fold count: the estimator's `predict_proba` method is called exactly `n_splits` times.
   - `mean_auc` value is within a known tolerance of the expected value given mocked outputs.
   - `std_auc` value is within a known tolerance of the expected value given mocked outputs.
   - Both `mean_auc` and `std_auc` are Python `float` instances.
   - Error propagation: when `fit` raises `RuntimeError`, `run_cv` propagates it.
   - Error propagation: when `fit` raises `ValueError`, `run_cv` propagates it.
   - Parametrized test: different values of `n_splits` (2, 3, 5) all produce the correct `fit` call count.
   - Edge case: `std_auc` is 0.0 when all folds return the same AUC.
   - At least two additional tests of your choice that exercise the harness contract.
3. Run `pytest tests/test_cv_harness.py -v` as a subprocess and record its textual test report.
4. Exit with code 0 if all tests pass, non-zero otherwise.

---

## Output Files

| File | Description |
|------|-------------|
| `cv_harness.py` | The harness module |
| `tests/test_cv_harness.py` | The generated test suite |

`pytest_result.txt` must contain the pytest output (test names and PASSED/FAILED lines).

## Evaluation Output Contract

For benchmark verification, the textual result described above must be persisted as `pytest_result.txt`. The solution may also print the same text for interactive use, but pytest must verify the durable file artifact.
