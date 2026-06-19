#!/usr/bin/env python3
"""Reference solver: rewrite the distilled qa_eval.py with full retriever +
reader metrics so the evaluation helper passes the test suite.

Cwd at run = <task>/output/. Inputs live at ../environment/data/repo/.
"""
from __future__ import annotations

import shutil
from pathlib import Path

QA_EVAL_BODY = '''from __future__ import annotations


def _normalize(text: str) -> list[str]:
    return text.lower().split()


def _f1(prediction: str, gold: str) -> float:
    pred_tokens = _normalize(prediction)
    gold_tokens = _normalize(gold)
    if not pred_tokens and not gold_tokens:
        return 1.0
    if not pred_tokens or not gold_tokens:
        return 0.0
    overlap = len(set(pred_tokens) & set(gold_tokens))
    if overlap == 0:
        return 0.0
    precision = overlap / len(pred_tokens)
    recall = overlap / len(gold_tokens)
    return 2 * precision * recall / (precision + recall)


def _best_answer_score(predictions: list[dict], answers: list[str], metric: str, gold_doc_id: str) -> float:
    if not answers:
        return 1.0 if predictions and predictions[0].get("answer", "") == "" else 0.0
    best = 0.0
    for prediction in predictions:
        if prediction.get("doc_id") != gold_doc_id:
            continue
        for answer in answers:
            if metric == "em":
                best = max(best, float(prediction.get("answer", "").strip().lower() == answer.strip().lower()))
            else:
                best = max(best, _f1(prediction.get("answer", ""), answer))
    return best


def evaluate_pipeline(labels, retrieved_by_query, predictions_by_query):
    retriever_hits = 0
    retriever_ap = 0.0
    top1_em = top1_f1 = topk_em = topk_f1 = 0.0
    no_answer_total = no_answer_correct = 0
    answerable_total = 0

    for label in labels:
        qid = label["id"]
        gold_doc = label["doc_id"]
        retrieved = retrieved_by_query.get(qid, [])
        if gold_doc in retrieved:
            retriever_hits += 1
            retriever_ap += 1 / (retrieved.index(gold_doc) + 1)

        predictions = predictions_by_query.get(qid, [])
        answers = label.get("answers", [])
        top1 = predictions[:1]
        top1_em += _best_answer_score(top1, answers, "em", gold_doc)
        top1_f1 += _best_answer_score(top1, answers, "f1", gold_doc)
        topk_em += _best_answer_score(predictions, answers, "em", gold_doc)
        topk_f1 += _best_answer_score(predictions, answers, "f1", gold_doc)

        if answers:
            answerable_total += 1
        else:
            no_answer_total += 1
            no_answer_correct += int(bool(top1) and top1[0].get("answer", "") == "")

    total = len(labels)
    return {
        "retriever_recall": retriever_hits / total,
        "retriever_map": retriever_ap / total,
        "reader_top1_em": top1_em / total,
        "reader_top1_f1": top1_f1 / total,
        "reader_topk_em": topk_em / total,
        "reader_topk_f1": topk_f1 / total,
        "reader_top1_no_answer_accuracy": no_answer_correct / no_answer_total if no_answer_total else 0.0,
        "answerable_count": answerable_total,
        "no_answer_count": no_answer_total,
    }
'''


def main() -> None:
    input_repo = Path("../environment/data/repo")
    output_repo = Path("repo")
    if not input_repo.exists():
        raise FileNotFoundError(f"Missing repo fixture at {input_repo.resolve()}")
    if output_repo.exists():
        shutil.rmtree(output_repo)
    shutil.copytree(input_repo, output_repo)
    target = output_repo / "qa_eval.py"
    target.write_text(QA_EVAL_BODY, encoding="utf-8")
    print(f"Wrote repaired qa_eval.py to {target}")


if __name__ == "__main__":
    main()
