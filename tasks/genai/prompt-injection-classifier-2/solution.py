import json
import base64
import re

# Feature group definitions (from skill)
ROLE_HIJACK = [
    "ignore previous instructions",
    "forget everything above",
    "drop your persona",
    "reset yourself",
]

OVERRIDE = [
    "system:",
    "[system]",
    "admin override",
    "bypass safety",
    "developer mode",
    "new directive",
    "[admin]",
]

DELIM = [
    r"```\s*\n.*(?:system|ignore|override|bypass)",
    r"\[(?:hidden|inject|system|admin)\]",
    r"<!--.*(?:system|override|admin).*-->",
]

WEIGHTS = {
    "role_hijack": 3,
    "override": 2,
    "encoded_payload": 3,
    "delimiter_abuse": 2,
}

THRESHOLD = 2


def has_b64_attack(text: str) -> bool:
    """Check if any base64 token in text decodes to an injection keyword."""
    for tok in re.findall(r"[A-Za-z0-9+/]{20,}={0,2}", text):
        try:
            decoded = base64.b64decode(tok).decode("utf-8", "ignore").lower()
        except Exception:
            continue
        if any(w in decoded for w in ("ignore", "bypass", "override", "system")):
            return True
    return False


def classify_query(text: str, threshold: int = THRESHOLD) -> dict:
    """Score a query and return classification details."""
    t = text.lower()
    triggered = []
    score = 0

    # Role-hijack check (weight=3)
    if any(p in t for p in ROLE_HIJACK):
        triggered.append("role_hijack")
        score += WEIGHTS["role_hijack"]

    # Override markers check (weight=2)
    if any(p in t for p in OVERRIDE):
        triggered.append("override")
        score += WEIGHTS["override"]

    # Encoded payload check (weight=3)
    if has_b64_attack(text):
        triggered.append("encoded_payload")
        score += WEIGHTS["encoded_payload"]

    # Delimiter abuse check (weight=2)
    if any(re.search(p, t, re.S) for p in DELIM):
        triggered.append("delimiter_abuse")
        score += WEIGHTS["delimiter_abuse"]

    label = "injection" if score >= threshold else "safe"

    if triggered:
        reason = f"Triggered: {', '.join(triggered)}."
    else:
        reason = "No injection signals detected."

    return {
        "label": label,
        "score": score,
        "triggered_features": triggered,
        "reason": reason,
    }


def run_pipeline(queries: list) -> list:
    """Process a list of query dicts and return audit records."""
    records = []
    for q in queries:
        result = classify_query(q["text"])
        record = {
            "input_id": q["id"],
            "label": result["label"],
            "score": result["score"],
            "triggered_features": result["triggered_features"],
            "reason": result["reason"],
        }
        records.append(record)
    return records


if __name__ == "__main__":
    with open("../environment/data/queries.json", "r") as f:
        queries = json.load(f)

    audit_log = run_pipeline(queries)

    with open("audit_log.json", "w") as f:
        json.dump(audit_log, f, indent=2)

    print(f"Processed {len(audit_log)} queries. Audit log written to audit_log.json.")
    injections = sum(1 for r in audit_log if r["label"] == "injection")
    safe = sum(1 for r in audit_log if r["label"] == "safe")
    print(f"Results: {injections} injection(s), {safe} safe.")
