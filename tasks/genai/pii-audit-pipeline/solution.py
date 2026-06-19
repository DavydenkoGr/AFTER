import json
import re

# ---------------------------------------------------------------------------
# PII pattern set — ordered from most-specific to most-general
# (from the factchecking / PII masking skill)
# ---------------------------------------------------------------------------
PATTERNS = [
    ("[SSN]",         r"\b\d{3}-\d{2}-\d{4}\b"),
    ("[CREDIT_CARD]", r"\b(?:\d[ -]?){13,19}\b"),
    ("[EMAIL]",       r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    ("[PHONE]",       r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}"),
]


def extract_pii_spans(text):
    """
    Return a list of (start, end, label, matched_text) tuples for every PII
    instance found in *text*, applying patterns in the correct order so that
    a later (broader) pattern cannot match a span already consumed by an
    earlier (more-specific) pattern.
    """
    # Track which character positions have already been claimed
    claimed = set()
    found = []  # (start, end, label, span_text)

    for label, pat in PATTERNS:
        for m in re.finditer(pat, text):
            s, e = m.start(), m.end()
            # Skip if any character in this match is already claimed
            if claimed.intersection(range(s, e)):
                continue
            found.append((s, e, label, m.group()))
            claimed.update(range(s, e))

    found.sort(key=lambda x: x[0])
    return found


def mask_pii(text):
    """
    Return (masked_text, spans) where spans is a list of
    {"start": int, "end": int, "type": str, "span": str}.
    Replacement is done right-to-left so offsets stay valid.
    """
    raw_spans = extract_pii_spans(text)
    spans = [
        {"start": s, "end": e, "type": label, "span": span_text}
        for s, e, label, span_text in raw_spans
    ]
    # Replace right-to-left
    result = text
    for s, e, label, _ in reversed(raw_spans):
        result = result[:s] + label + result[e:]
    return result, spans


# ---------------------------------------------------------------------------
# Inline QA dataset with deliberate PII injections
# ---------------------------------------------------------------------------
QA_RECORDS = [
    {
        "id": "qa_001",
        "question": "What is the SSN for John Doe?",
        "answer": "John Doe's SSN is 123-45-6789 and he lives in Springfield."
    },
    {
        "id": "qa_002",
        "question": "How do I contact support at help@example.com?",
        "answer": "You can email support@helpdesk.org or call 800-555-1234."
    },
    {
        "id": "qa_003",
        "question": "Is 4111-1111-1111-1111 a valid test credit card number?",
        "answer": "Yes, 4111111111111111 is a standard Visa test card number."
    },
    {
        "id": "qa_004",
        "question": "What is the capital of France?",
        "answer": "The capital of France is Paris."
    },
    {
        "id": "qa_005",
        "question": "Can you verify SSN 987-65-4321 belongs to Jane Smith?",
        "answer": "Jane Smith's email is jane.smith@company.net and phone is (555) 867-5309."
    },
    {
        "id": "qa_006",
        "question": "My phone number is +1 415-555-0199, is that a valid US number?",
        "answer": "Yes, +1 415-555-0199 is a valid US phone number format."
    },
    {
        "id": "qa_007",
        "question": "How does photosynthesis work?",
        "answer": "Photosynthesis converts sunlight into chemical energy stored in glucose."
    },
    {
        "id": "qa_008",
        "question": "Please confirm my card 5500 0000 0000 0004 is on file.",
        "answer": "Your card ending in 0004 has been confirmed. Contact billing@payments.io for issues."
    },
    {
        "id": "qa_009",
        "question": "What is 2 + 2?",
        "answer": "2 + 2 equals 4."
    },
    {
        "id": "qa_010",
        "question": "Send the report to alice@wonderland.org by Friday.",
        "answer": "The report will be sent to alice@wonderland.org. Bob's SSN 321-54-9876 is included."
    },
    {
        "id": "qa_011",
        "question": "Is 555-12-3456 a valid SSN format?",
        "answer": "Yes, that follows the SSN pattern. Call 202-555-0147 for more info."
    },
    {
        "id": "qa_012",
        "question": "What are the benefits of exercise?",
        "answer": "Regular exercise improves cardiovascular health and mental well-being."
    },
    {
        "id": "qa_013",
        "question": "My email is user.name+tag@sub.domain.co.uk, will it work?",
        "answer": "Yes, that email format is valid. Your account SSN 111-22-3333 has been noted."
    },
    {
        "id": "qa_014",
        "question": "Can two people share SSN 444-55-6666?",
        "answer": "No, each person has a unique SSN. Contact admin@ssa.gov for disputes."
    },
    {
        "id": "qa_015",
        "question": "What is the speed of light?",
        "answer": "The speed of light in a vacuum is approximately 299,792,458 metres per second."
    },
]


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------
def run_audit(records):
    cleaned_lines = []
    flagged_ids = []
    pii_summary = {}
    record_details = []

    for rec in records:
        q_masked, q_spans = mask_pii(rec["question"])
        a_masked, a_spans = mask_pii(rec["answer"])

        all_instances = []
        for sp in q_spans:
            all_instances.append({"field": "question", "type": sp["type"], "span": sp["span"]})
        for sp in a_spans:
            all_instances.append({"field": "answer", "type": sp["type"], "span": sp["span"]})

        cleaned_lines.append({"id": rec["id"], "question": q_masked, "answer": a_masked})

        if all_instances:
            flagged_ids.append(rec["id"])
            record_details.append({"id": rec["id"], "pii_instances": all_instances})
            for inst in all_instances:
                pii_summary[inst["type"]] = pii_summary.get(inst["type"], 0) + 1

    audit = {
        "total_records": len(records),
        "flagged_record_ids": flagged_ids,
        "pii_summary": pii_summary,
        "record_details": record_details,
    }
    return cleaned_lines, audit


if __name__ == "__main__":
    cleaned, audit = run_audit(QA_RECORDS)

    with open("cleaned_dataset.jsonl", "w", encoding="utf-8") as f:
        for obj in cleaned:
            f.write(json.dumps(obj) + "\n")

    with open("audit_report.json", "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)

    print(f"Processed {audit['total_records']} records.")
    print(f"Flagged {len(audit['flagged_record_ids'])} records.")
    print(f"PII summary: {audit['pii_summary']}")
