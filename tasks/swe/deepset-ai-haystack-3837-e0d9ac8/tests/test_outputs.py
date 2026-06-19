from __future__ import annotations

import importlib.util
import logging
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "output" / "repo" / "preprocessor.py"


def _module():
    spec = importlib.util.spec_from_file_location("preprocessor", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_long_documents_raise_actionable_warning(caplog):
    m = _module()
    caplog.set_level(logging.WARNING)
    docs = [m.Document(content="x" * 12, id="doc-1")]
    assert m.PreProcessor(max_chars_check=10).process(docs) == docs
    assert "Document doc-1 is 12 characters long after preprocessing" in caplog.text
    assert "maximum length should be 10" in caplog.text


def test_short_documents_do_not_create_warning_noise(caplog):
    m = _module()
    caplog.set_level(logging.WARNING)
    docs = [m.Document(content="short", id="doc-2")]
    assert m.PreProcessor(max_chars_check=10).process(docs) == docs
    assert caplog.text == ""


def test_custom_threshold_is_respected(caplog):
    m = _module()
    caplog.set_level(logging.WARNING)
    docs = [m.Document(content="x" * 12, id="doc-3")]
    m.PreProcessor(max_chars_check=20).process(docs)
    assert caplog.text == ""
