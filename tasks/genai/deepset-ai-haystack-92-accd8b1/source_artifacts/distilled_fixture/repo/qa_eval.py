from __future__ import annotations


def evaluate_pipeline(labels, retrieved_by_query, predictions_by_query):
    correct = 0
    for label in labels:
        retrieved = retrieved_by_query.get(label["id"], [])
        if label["doc_id"] in retrieved:
            correct += 1
    return {"retriever_recall": correct / len(labels)}
