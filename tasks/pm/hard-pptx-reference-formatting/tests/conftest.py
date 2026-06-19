"""Shared fixtures for task evaluation tests.

Set TASK_WORKSPACE env var to the agent's working directory.
Tests resolve all file paths relative to this workspace.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def workspace() -> Path:
    """Return the workspace directory where the agent produced output."""
    ws = os.environ.get("TASK_WORKSPACE", "/root")
    path = Path(ws).resolve()
    if not path.is_dir():
        pytest.skip(f"Workspace not found: {path}")
    return path
