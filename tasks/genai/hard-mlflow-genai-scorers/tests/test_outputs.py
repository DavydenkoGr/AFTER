from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
INPUT_REPO = ROOT / "environment" / "data" / "repo"
REPO = ROOT / "output" / "repo"
HIDDEN_ROOT = ROOT / "tests/.ground_truth"
VALIDATION = ROOT / "output" / "validation_result.json"
HIDDEN_TESTS = ['tests/cli/test_scorers.py']
TEST_COMMAND = ['python3', '-m', 'pytest', '-q', 'tests/cli/test_scorers.py']
PYTHONPATH_EXTRA = '.'
TEST_DESCRIPTION = "MLflow scorer CLI tests restored from the base snapshot"
MLFLOW_SQLITE_TRACKING = True
TEST_TIMEOUT = 300


@pytest.fixture(scope="session", autouse=True)
def run_solution():
    pass


def _restore_hidden_tests() -> None:
    for rel in HIDDEN_TESTS:
        src = HIDDEN_ROOT / rel
        dst = REPO / rel
        assert src.exists(), f"Missing hidden test fixture: {rel}"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def _run(cmd: list[str], timeout: int = 240) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    pythonpath_entries = [str(REPO)]
    if PYTHONPATH_EXTRA:
        pythonpath_entries.insert(0, str(REPO / PYTHONPATH_EXTRA))
    if env.get("PYTHONPATH"):
        pythonpath_entries.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(pythonpath_entries)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if MLFLOW_SQLITE_TRACKING:
        db_path = ROOT / "output" / "validation_mlflow.sqlite"
        if db_path.exists():
            db_path.unlink()
        env["MLFLOW_TRACKING_URI"] = f"sqlite:///{db_path}"
    return subprocess.run(
        cmd,
        cwd=REPO,
        env=env,
        text=True,
        capture_output=True,
        timeout=timeout,
    )


def test_repository_snapshot_is_present():
    assert INPUT_REPO.exists(), "environment/data/repo missing; run data_generator.py"
    assert REPO.exists(), "output/repo missing; write the patched repository copy there"
    assert sum(1 for path in REPO.rglob("*") if path.is_file()) >= 10
    for rel in HIDDEN_TESTS:
        assert (HIDDEN_ROOT / rel).exists()


def test_featurebench_contract_files_are_localized():
    assert (ROOT / "source_artifacts" / "patch.diff").exists()
    assert (ROOT / "source_artifacts" / "test_patch.diff").exists()
    assert HIDDEN_TESTS
    contract = json.loads((ROOT / "environment" / "data" / "scorer_contract.json").read_text())
    assert contract["hidden_tests"] == HIDDEN_TESTS
    assert "mlflow.genai.scorers" in contract["required_surfaces"]


def test_scorer_audit_documents_restored_surface():
    audit_path = ROOT / "output" / "scorer_audit.json"
    assert audit_path.exists()
    audit = json.loads(audit_path.read_text())
    expected_paths = json.loads((HIDDEN_ROOT / "solution_paths.json").read_text())
    # restored_files: set-equality (ordering is not load-bearing) with a
    # documented minimum cardinality. The solver derives the set from the
    # files touched while making the visible CLI test pass.
    restored = set(audit["restored_files"])
    assert restored == set(expected_paths), (
        f"restored_files mismatch: missing={set(expected_paths) - restored}, "
        f"extra={restored - set(expected_paths)}"
    )
    assert audit["restored_file_count"] >= 10
    assert audit["hidden_tests"] == HIDDEN_TESTS
    assert {"mlflow.genai.scorers", "mlflow cli scorers", "sqlite tracking store"}.issubset(set(audit["required_surfaces"]))


def test_hidden_source_tests_pass():
    _restore_hidden_tests()
    proc = _run(TEST_COMMAND, timeout=TEST_TIMEOUT)
    VALIDATION.write_text(
        json.dumps(
            {
                "test_description": TEST_DESCRIPTION,
                "command": TEST_COMMAND,
                "returncode": proc.returncode,
                "stdout": proc.stdout[-4000:],
                "stderr": proc.stderr[-4000:],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
