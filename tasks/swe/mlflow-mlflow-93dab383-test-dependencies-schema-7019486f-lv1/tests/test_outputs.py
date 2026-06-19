from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "output" / "repo"
OUTPUT_REPO = REPO
HIDDEN_ROOT = ROOT / "tests/.ground_truth"
HIDDEN_TESTS = ['tests/models/test_dependencies_schema.py']
TEST_COMMAND = ['python3', '-m', 'pytest', '-q', 'tests/models/test_dependencies_schema.py']
PYTHONPATH_EXTRA = '.'
TEST_DESCRIPTION = "MLflow dependencies schema tests restored from the base snapshot"
MLFLOW_SQLITE_TRACKING = False
TEST_TIMEOUT = 240


def _prepare_repo_copy(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    shutil.copytree(OUTPUT_REPO, repo)
    for rel in HIDDEN_TESTS:
        src = HIDDEN_ROOT / rel
        dst = repo / rel
        assert src.exists(), f"Missing hidden test fixture: {rel}"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    return repo


def _run(repo: Path, cmd: list[str], timeout: int = 240) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    pythonpath_entries = [str(repo)]
    if PYTHONPATH_EXTRA:
        pythonpath_entries.insert(0, str(repo / PYTHONPATH_EXTRA))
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
        cwd=repo,
        env=env,
        text=True,
        capture_output=True,
        timeout=timeout,
    )


def test_repository_snapshot_is_present():
    assert REPO.exists(), "output/repo missing; run solve.sh"
    assert sum(1 for path in REPO.rglob("*") if path.is_file()) >= 10
    for rel in HIDDEN_TESTS:
        assert (HIDDEN_ROOT / rel).exists()


def test_repaired_repository_is_output_artifact():
    assert OUTPUT_REPO.exists(), "output/repo missing; run solve.sh"
    assert (OUTPUT_REPO / "mlflow" / "__init__.py").exists()
    assert (OUTPUT_REPO / "mlflow" / "models" / "dependencies_schemas.py").exists()


def test_featurebench_contract_files_are_localized():
    assert (ROOT / "source_artifacts" / "patch.diff").exists()
    assert (ROOT / "source_artifacts" / "test_patch.diff").exists()
    assert HIDDEN_TESTS


def test_hidden_source_tests_pass(tmp_path):
    repo = _prepare_repo_copy(tmp_path)
    proc = _run(repo, TEST_COMMAND, timeout=TEST_TIMEOUT)
    assert proc.returncode == 0, proc.stdout + proc.stderr
