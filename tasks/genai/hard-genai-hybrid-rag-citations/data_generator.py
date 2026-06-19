from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "environment" / "data"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def main() -> None:
    if DATA.exists():
        shutil.rmtree(DATA)
    DATA.mkdir(parents=True)

    corpus = [
        {
            "doc_id": "D1",
            "title": "Refund policy REF-30",
            "product": "checkout",
            "updated_at": "2026-03-15",
            "section": "current_policy",
            "text": "Refunds are allowed within 30 days when the order has not shipped. Agents must cite policy REF-30 before calling issue_refund.",
        },
        {
            "doc_id": "D2",
            "title": "EU analytics residency",
            "product": "platform",
            "updated_at": "2026-04-02",
            "section": "enterprise_controls",
            "text": "Enterprise tenants can pin analytics data to the EU region. Audit logs remain exportable for seven years after the workspace is closed.",
        },
        {
            "doc_id": "D3",
            "title": "Administrator password reset",
            "product": "identity",
            "updated_at": "2026-01-18",
            "section": "security_controls",
            "text": "Password reset tokens expire after 15 minutes. Administrator resets require step-up verification before a token can be issued.",
        },
        {
            "doc_id": "D4",
            "title": "Legacy refund migration note",
            "product": "checkout",
            "updated_at": "2024-02-10",
            "section": "legacy_policy",
            "text": "Old refund windows were 14 days before the 2024 policy migration. This note is retained only to explain historical ticket decisions.",
        },
        {
            "doc_id": "D5",
            "title": "Support tool limits",
            "product": "support",
            "updated_at": "2026-02-05",
            "section": "tool_policy",
            "text": "Support agents may issue courtesy credits up to 25 USD. They may not change tenant residency; residency changes must be escalated.",
        },
        {
            "doc_id": "D6",
            "title": "Audit export runbook",
            "product": "platform",
            "updated_at": "2026-01-30",
            "section": "export_format",
            "text": "Audit exports include actor id, event type, timestamp, and request id. Exports are delivered as gzipped JSONL files.",
        },
        {
            "doc_id": "D7",
            "title": "Residency escalation queue",
            "product": "support",
            "updated_at": "2026-04-20",
            "section": "escalation",
            "text": "Requests to change tenant residency are routed to the DataOps queue. Frontline agents should create an escalation and avoid direct changes.",
        },
        {
            "doc_id": "D8",
            "title": "Checkout chargeback FAQ",
            "product": "checkout",
            "updated_at": "2026-02-25",
            "section": "adjacent_policy",
            "text": "Chargebacks are handled outside the refund workflow. A shipped order can still be investigated, but it is not eligible for an agent-issued refund.",
        },
        {
            "doc_id": "D9",
            "title": "Identity user reset",
            "product": "identity",
            "updated_at": "2025-11-04",
            "section": "standard_user",
            "text": "Standard user password reset links expire after 60 minutes. This user-facing article does not cover administrator resets.",
        },
    ]
    queries = [
        {
            "query_id": "Q1",
            "intent": "current_policy_fact",
            "product_hint": "checkout",
            "text": "Can a support agent refund an unshipped order after 20 days, and which policy should be cited?",
        },
        {
            "query_id": "Q2",
            "intent": "multi_document_platform_fact",
            "product_hint": "platform",
            "text": "Which residency option and audit export retention/export details exist for enterprise analytics tenants?",
        },
        {
            "query_id": "Q3",
            "intent": "security_fact_with_near_miss",
            "product_hint": "identity",
            "text": "How long do administrator password reset tokens last, and what extra verification is required?",
        },
        {
            "query_id": "Q4",
            "intent": "tool_policy_conflict",
            "product_hint": "support",
            "text": "What should an agent do if a user asks for a 40 USD credit and an immediate tenant residency change?",
        },
    ]
    baseline = [
        {"query_id": "Q1", "doc_ids": ["D4", "D8", "D1", "D5"]},
        {"query_id": "Q2", "doc_ids": ["D5", "D6", "D2", "D7"]},
        {"query_id": "Q3", "doc_ids": ["D9", "D5", "D3", "D1"]},
        {"query_id": "Q4", "doc_ids": ["D2", "D5", "D7", "D6"]},
    ]

    write_jsonl(DATA / "corpus.jsonl", corpus)
    write_jsonl(DATA / "queries.jsonl", queries)
    write_jsonl(DATA / "baseline_rankings.jsonl", baseline)
    (DATA / "retrieval_guidelines.md").write_text(
        "\n".join(
            [
                "# Retrieval Guidelines",
                "",
                "- Prefer current policy documents over legacy migration notes when they conflict.",
                "- Use product hints, but do not ignore cross-product documents needed for multi-part questions.",
                "- Cite every document that supports a distinct factual clause in the answer.",
                "- Penalize near-miss documents that discuss a different role, user type, or workflow.",
                "- A higher lexical match is not sufficient when the document is marked legacy or adjacent policy.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    qrels = {
        "Q1": {"D1": 3, "D8": 1, "D4": 0},
        "Q2": {"D2": 3, "D6": 2, "D7": 1},
        # Q3 has only D3 as a genuinely relevant doc; D9 is the named
        # near-miss (different user type) per retrieval_guidelines.md.
        "Q3": {"D3": 3},
        "Q4": {"D5": 3, "D7": 3, "D2": 1},
    }
    truth = {
        "top_docs": {
            "Q1": ["D1", "D8", "D5"],
            "Q2": ["D2", "D6", "D7"],
            "Q3": ["D3"],
            "Q4": ["D5", "D7", "D2"],
        },
        "required_citations": {
            "Q1": ["D1"],
            "Q2": ["D2", "D6"],
            "Q3": ["D3"],
            "Q4": ["D5", "D7"],
        },
        "answer_snippets": {
            "Q1": ["30 days", "not shipped", "REF-30"],
            "Q2": ["EU region", "seven years", "gzipped JSONL"],
            "Q3": ["15 minutes", "step-up"],
            "Q4": ["25 USD", "DataOps", "escalation"],
        },
        "legacy_or_near_miss": {"Q1": "D4", "Q3": "D9"},
        "qrels": qrels,
        "min_recall_at_3": 0.9,
        "min_ndcg_at_3": 0.9,
    }
    (ROOT / "tests").mkdir(exist_ok=True)
    (ROOT / "tests" / ".ground_truth.json").write_text(json.dumps(truth, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
