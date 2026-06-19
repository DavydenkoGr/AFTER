from __future__ import annotations


class HaystackError(Exception):
    pass


class DocumentStore:
    def __init__(self):
        self.calls = []

    def query_by_embedding(self, query_emb, filters=None, top_k=10, index=None, headers=None, scale_score=True):
        self.calls.append({"query_emb": query_emb, "filters": filters, "top_k": top_k, "index": index})
        return [{"embedding": query_emb, "filters": filters}]


def query_by_embedding_batch(store, query_embs, filters=None, top_k=10, index=None, headers=None, scale_score=True):
    results = []
    for query_emb in query_embs:
        results.append(store.query_by_embedding(query_emb, filters=filters, top_k=top_k, index=index, headers=headers, scale_score=scale_score))
    return results


def retrieve_batch(store, queries, embed_queries, filters=None, top_k=10, index=None):
    query_embs = embed_queries(queries)
    return [
        store.query_by_embedding(query_emb, filters=filters, top_k=top_k, index=index)
        for query_emb in query_embs
    ]
