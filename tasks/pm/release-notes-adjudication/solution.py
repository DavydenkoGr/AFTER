
import atexit as _sb_atexit
import sys as _sb_sys
from pathlib import Path as _sb_Path


class _SbBenchOutputTee:
    def __init__(self, *streams):
        self._streams = streams

    def write(self, data):
        for stream in self._streams:
            stream.write(data)
        return len(data)

    def flush(self):
        for stream in self._streams:
            stream.flush()

    @property
    def encoding(self):
        return getattr(_sb_sys.__stdout__, "encoding", "utf-8")


def _capture_output(artifact_name):
    output_dir = _sb_Path.cwd() if _sb_Path.cwd().name == "output" else _sb_Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    artifact = output_dir / artifact_name
    stream = artifact.open("w", encoding="utf-8")
    _sb_sys.stdout = _SbBenchOutputTee(_sb_sys.stdout, stream)
    _sb_atexit.register(stream.flush)


if __name__ == "__main__":
    _capture_output('evidence_summary.txt')

import json
import re

# ---------------------------------------------------------------------------
# Closed evidence pack  (engineering metrics)
# ---------------------------------------------------------------------------
EVIDENCE_PACK = {
    "api_latency_reduction_pct":   42.3,
    "max_concurrent_users":        950,
    "error_rate_pct":              0.3,
    "throughput_increase_pct":     18.7,
    "memory_usage_reduction_pct":  31.0,
    "build_time_reduction_pct":    50.2,
    "test_coverage_pct":           87.0,
    "uptime_pct":                  99.95,
    "p99_latency_ms":              120,
    "cache_hit_rate_pct":          78.5,
    "deploy_frequency_per_week":   5,
    "db_query_time_reduction_pct": 22.0,
}

# ---------------------------------------------------------------------------
# Release-note claims
# ---------------------------------------------------------------------------
CLAIMS = [
    "API latency reduced by 40%",
    "Supports up to 1000 concurrent users",
    "Error rate below 0.5%",
    "Throughput increased by 25%",
    "Memory usage reduced by 30%",
    "Build time cut in half (50% reduction)",
    "Test coverage exceeds 90%",
    "System uptime is 99.99%",
    "P99 latency is under 100 ms",
    "Cache hit rate improved to 80%",
    "Deployment frequency increased to 5 times per week",
    "Mobile app startup time reduced by 35%",
]

# ---------------------------------------------------------------------------
# Claim definitions: (evidence_key, operator, asserted_value)
# operator: '>='  means evidence >= asserted  → true_positive
#           '<='  means evidence <= asserted  → true_positive
#           None  means no evidence key exists → unverifiable
# ---------------------------------------------------------------------------
CLAIM_SPECS = [
    # "API latency reduced by 40%"  — evidence says 42.3 >= 40  ✓
    ("api_latency_reduction_pct",   ">=", 40.0),
    # "Supports up to 1000 concurrent users" — evidence says 950 < 1000  ✗
    ("max_concurrent_users",         ">=", 1000.0),
    # "Error rate below 0.5%" — evidence says 0.3 <= 0.5  ✓
    ("error_rate_pct",               "<=", 0.5),
    # "Throughput increased by 25%" — evidence says 18.7 < 25  ✗
    ("throughput_increase_pct",      ">=", 25.0),
    # "Memory usage reduced by 30%" — evidence says 31.0 >= 30  ✓
    ("memory_usage_reduction_pct",   ">=", 30.0),
    # "Build time cut in half (50% reduction)" — evidence says 50.2 >= 50  ✓
    ("build_time_reduction_pct",     ">=", 50.0),
    # "Test coverage exceeds 90%" — evidence says 87.0 < 90  ✗
    ("test_coverage_pct",            ">=", 90.0),
    # "System uptime is 99.99%" — evidence says 99.95 < 99.99  ✗
    ("uptime_pct",                   ">=", 99.99),
    # "P99 latency is under 100 ms" — evidence says 120 > 100  ✗
    ("p99_latency_ms",               "<=", 100.0),
    # "Cache hit rate improved to 80%" — evidence says 78.5 < 80  ✗
    ("cache_hit_rate_pct",           ">=", 80.0),
    # "Deployment frequency increased to 5 times per week" — evidence says 5 >= 5  ✓
    ("deploy_frequency_per_week",    ">=", 5.0),
    # "Mobile app startup time reduced by 35%" — no evidence key  → unverifiable
    (None,                           None, None),
]

# ---------------------------------------------------------------------------
# Adjudication logic  (citation / claim checking pattern from skill)
# ---------------------------------------------------------------------------
def adjudicate(claim: str, spec: tuple, evidence_pack: dict) -> dict:
    """
    Adjudicate a single claim against the closed evidence pack.
    Returns an evidence packet dict.
    """
    evidence_key, operator, asserted_value = spec

    # --- unverifiable: no matching metric in the pack ---
    if evidence_key is None or evidence_key not in evidence_pack:
        return {
            "claim":            claim,
            "verdict":          "unverifiable",
            "matched_evidence": None,
            "explanation":      (
                "No matching metric found in the evidence pack; "
                "the claim cannot be adjudicated."
            ),
        }

    measured = float(evidence_pack[evidence_key])
    asserted = float(asserted_value)

    if operator == ">=":
        supported = measured >= asserted
        direction_text = (
            f"measured value {measured} "
            f"{'≥' if supported else '<'} asserted {asserted}"
        )
    elif operator == "<=":
        supported = measured <= asserted
        direction_text = (
            f"measured value {measured} "
            f"{'≤' if supported else '>'} asserted {asserted}"
        )
    else:
        supported = False
        direction_text = "unknown operator"

    verdict = "true_positive" if supported else "false_positive"
    action  = "supports" if supported else "contradicts"

    explanation = (
        f"Evidence key '{evidence_key}' {action} the claim: {direction_text}."
    )

    return {
        "claim":            claim,
        "verdict":          verdict,
        "matched_evidence": evidence_key,
        "explanation":      explanation,
    }


def main():
    assert len(CLAIMS) == len(CLAIM_SPECS) == 12, "Must have exactly 12 claims"

    packets = [
        adjudicate(claim, spec, EVIDENCE_PACK)
        for claim, spec in zip(CLAIMS, CLAIM_SPECS)
    ]

    # --- write output ---
    with open("evidence_packets.json", "w", encoding="utf-8") as fh:
        json.dump(packets, fh, indent=2, ensure_ascii=False)

    # --- stdout summary ---
    counts = {"true_positive": 0, "false_positive": 0, "unverifiable": 0}
    for p in packets:
        counts[p["verdict"]] += 1

    print(f"true_positive: {counts['true_positive']}")
    print(f"false_positive: {counts['false_positive']}")
    print(f"unverifiable: {counts['unverifiable']}")


if __name__ == "__main__":
    main()
