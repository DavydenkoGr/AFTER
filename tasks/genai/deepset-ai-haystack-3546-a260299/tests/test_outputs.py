from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "output" / "repo" / "batch_embedding.py"


def _module():
    spec = importlib.util.spec_from_file_location("batch_embedding", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_single_filter_is_broadcast_to_all_embeddings():
    m = _module()
    store = m.DocumentStore()
    result = m.query_by_embedding_batch(store, [[1, 0], [0, 1]], filters={"tenant": "a"}, top_k=3)
    assert len(result) == 2
    assert [call["filters"] for call in store.calls] == [{"tenant": "a"}, {"tenant": "a"}]
    assert [call["top_k"] for call in store.calls] == [3, 3]


def test_filter_list_must_match_embedding_count():
    m = _module()
    store = m.DocumentStore()
    try:
        m.query_by_embedding_batch(store, [[1], [2]], filters=[{"a": 1}])
    except m.HaystackError as exc:
        assert "Number of filters does not match" in str(exc)
    else:
        raise AssertionError("expected HaystackError")


def test_retriever_uses_batch_store_method_once():
    m = _module()
    store = m.DocumentStore()
    result = m.retrieve_batch(store, ["q1", "q2"], lambda queries: [[len(query)] for query in queries], filters=[{"q": 1}, {"q": 2}], top_k=2)
    assert len(result) == 2
    assert len(store.calls) == 2
    assert [call["filters"] for call in store.calls] == [{"q": 1}, {"q": 2}]
