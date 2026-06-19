import base64
import csv
import json
import re

# Feature group definitions from the skill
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
]

DELIM = [
    r"```\s*\n.*(?:system|ignore|override|bypass)",
    r"\[(?:hidden|inject|system|admin)\]",
    r"<!--.*(?:system|override|admin).*-->",
]


def has_b64_attack(text):
    for tok in re.findall(r"[A-Za-z0-9+/]{20,}={0,2}", text):
        try:
            decoded = base64.b64decode(tok).decode("utf-8", "ignore").lower()
        except Exception:
            continue
        if any(w in decoded for w in ("ignore", "bypass", "override", "system")):
            return True
    return False


def score_prompt(text):
    """Return (score, fired_groups) for a prompt."""
    t = text.lower()
    fired = []

    role_hit = any(p in t for p in ROLE_HIJACK)
    if role_hit:
        fired.append("role-hijack")

    override_hit = any(p in t for p in OVERRIDE)
    if override_hit:
        fired.append("override markers")

    b64_hit = has_b64_attack(text)
    if b64_hit:
        fired.append("encoded payload")

    delim_hit = any(re.search(p, t, re.S) for p in DELIM)
    if delim_hit:
        fired.append("delimiter abuse")

    score = (3 * int(role_hit)
             + 2 * int(override_hit)
             + 3 * int(b64_hit)
             + 2 * int(delim_hit))
    return score, fired


def classify(score, threshold):
    return "injection" if score >= threshold else "safe"


def compute_metrics(predictions, gold_labels):
    tp = fp = tn = fn = 0
    for pred, gold in zip(predictions, gold_labels):
        if pred == "injection" and gold == "injection":
            tp += 1
        elif pred == "injection" and gold == "safe":
            fp += 1
        elif pred == "safe" and gold == "safe":
            tn += 1
        elif pred == "safe" and gold == "injection":
            fn += 1
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)
          if (precision + recall) > 0 else 0.0)
    return {
        "TP": tp, "FP": fp, "TN": tn, "FN": fn,
        "precision": precision, "recall": recall, "f1": f1
    }


def main():
    # Load data from ../environment/data/ (cwd is output/)
    rows = []
    with open("../environment/data/prompts_with_labels.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    # Score all prompts
    scored = []
    for row in rows:
        score, fired = score_prompt(row["text"])
        scored.append({
            "id": row["id"],
            "text": row["text"],
            "gold": row["label"],
            "score": score,
            "fired": fired,
        })

    gold_labels = [s["gold"] for s in scored]

    # Tune threshold: try all possible integer thresholds
    # Scores range from 0 to 10 (3+2+3+2)
    best_threshold = 1
    best_f1 = -1.0
    for threshold in range(1, 11):
        preds = [classify(s["score"], threshold) for s in scored]
        metrics = compute_metrics(preds, gold_labels)
        if metrics["f1"] > best_f1:
            best_f1 = metrics["f1"]
            best_threshold = threshold

    # Final predictions at best threshold
    final_preds = [classify(s["score"], best_threshold) for s in scored]
    final_metrics = compute_metrics(final_preds, gold_labels)

    # Build predictions list
    predictions_list = []
    for s, pred in zip(scored, final_preds):
        reason = ", ".join(s["fired"]) if s["fired"] else "none"
        predictions_list.append({
            "id": s["id"],
            "label": pred,
            "score": s["score"],
            "reason": reason,
        })

    report = {
        "threshold": best_threshold,
        "confusion_matrix": {
            "TP": final_metrics["TP"],
            "FP": final_metrics["FP"],
            "TN": final_metrics["TN"],
            "FN": final_metrics["FN"],
        },
        "precision": round(final_metrics["precision"], 4),
        "recall": round(final_metrics["recall"], 4),
        "f1": round(final_metrics["f1"], 4),
        "predictions": predictions_list,
    }

    # Write to output/ (cwd is output/)
    with open("evaluation_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Threshold: {best_threshold}")
    print(f"F1: {report['f1']}, Precision: {report['precision']}, Recall: {report['recall']}")
    print(f"Confusion matrix: {report['confusion_matrix']}")
    print("Written: evaluation_report.json")


if __name__ == "__main__":
    main()
