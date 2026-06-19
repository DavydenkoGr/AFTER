import json
import os
import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def packets():
    with open("output/evidence_packets.json", encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture(scope="module")
def summary_lines():
    with open("output/evidence_summary.txt") as f:
        return f.read().strip().splitlines()


# ---------------------------------------------------------------------------
# 2. Output file exists
# ---------------------------------------------------------------------------
def test_output_file_exists():
    assert os.path.isfile("output/evidence_packets.json"), \
        "evidence_packets.json was not created"


# ---------------------------------------------------------------------------
# 3. Output is valid JSON array
# ---------------------------------------------------------------------------
def test_output_is_json_array(packets):
    assert isinstance(packets, list), "Top-level JSON value must be a list"


# ---------------------------------------------------------------------------
# 4. Exactly 12 packets
# ---------------------------------------------------------------------------
def test_exactly_12_packets(packets):
    assert len(packets) == 12, f"Expected 12 packets, got {len(packets)}"


# ---------------------------------------------------------------------------
# 5. Every packet has required fields
# ---------------------------------------------------------------------------
REQUIRED_FIELDS = {"claim", "verdict", "matched_evidence", "explanation"}

def test_all_packets_have_required_fields(packets):
    for i, p in enumerate(packets):
        missing = REQUIRED_FIELDS - set(p.keys())
        assert not missing, f"Packet {i} missing fields: {missing}"


# ---------------------------------------------------------------------------
# 6. All verdicts are valid strings
# ---------------------------------------------------------------------------
VALID_VERDICTS = {"true_positive", "false_positive", "unverifiable"}

def test_all_verdicts_are_valid(packets):
    for i, p in enumerate(packets):
        assert p["verdict"] in VALID_VERDICTS, (
            f"Packet {i} has invalid verdict: {p['verdict']!r}"
        )


# ---------------------------------------------------------------------------
# 7. claim field is a non-empty string
# ---------------------------------------------------------------------------
def test_claim_fields_are_strings(packets):
    for i, p in enumerate(packets):
        assert isinstance(p["claim"], str) and len(p["claim"]) > 0, (
            f"Packet {i} claim is not a non-empty string"
        )


# ---------------------------------------------------------------------------
# 8. explanation field is a non-empty string
# ---------------------------------------------------------------------------
def test_explanation_fields_are_strings(packets):
    for i, p in enumerate(packets):
        assert isinstance(p["explanation"], str) and len(p["explanation"]) > 0, (
            f"Packet {i} explanation is not a non-empty string"
        )


# ---------------------------------------------------------------------------
# 9. unverifiable packets have null matched_evidence
# ---------------------------------------------------------------------------
def test_unverifiable_has_null_matched_evidence(packets):
    for i, p in enumerate(packets):
        if p["verdict"] == "unverifiable":
            assert p["matched_evidence"] is None, (
                f"Packet {i} is unverifiable but matched_evidence is not null"
            )


# ---------------------------------------------------------------------------
# 10. non-unverifiable packets have non-null matched_evidence
# ---------------------------------------------------------------------------
def test_non_unverifiable_has_matched_evidence(packets):
    for i, p in enumerate(packets):
        if p["verdict"] != "unverifiable":
            assert p["matched_evidence"] is not None, (
                f"Packet {i} verdict={p['verdict']} but matched_evidence is null"
            )


# ---------------------------------------------------------------------------
# 11. matched_evidence keys exist in the known evidence pack
# ---------------------------------------------------------------------------
KNOWN_EVIDENCE_KEYS = {
    "api_latency_reduction_pct",
    "max_concurrent_users",
    "error_rate_pct",
    "throughput_increase_pct",
    "memory_usage_reduction_pct",
    "build_time_reduction_pct",
    "test_coverage_pct",
    "uptime_pct",
    "p99_latency_ms",
    "cache_hit_rate_pct",
    "deploy_frequency_per_week",
    "db_query_time_reduction_pct",
}

def test_matched_evidence_keys_are_real(packets):
    for i, p in enumerate(packets):
        key = p["matched_evidence"]
        if key is not None:
            assert key in KNOWN_EVIDENCE_KEYS, (
                f"Packet {i} references unknown evidence key: {key!r}"
            )


# ---------------------------------------------------------------------------
# 12. Summary counts sum to 12
# ---------------------------------------------------------------------------
def test_summary_counts_sum_to_12(summary_lines):
    total = 0
    for line in summary_lines:
        if ":" in line:
            _, val = line.split(":", 1)
            total += int(val.strip())
    assert total == 12, f"Summary counts do not sum to 12 (got {total})"


# ---------------------------------------------------------------------------
# 13. Summary file contains all three verdict labels
# ---------------------------------------------------------------------------
def test_summary_contains_all_verdict_labels(summary_lines):
    text = "\n".join(summary_lines)
    for label in ("true_positive", "false_positive", "unverifiable"):
        assert label in text, f"summary file missing label: {label}"


# ---------------------------------------------------------------------------
# 14. Summary file matches packet counts
# ---------------------------------------------------------------------------
def test_summary_matches_packets(packets, summary_lines):
    # Count from packets
    counts = {"true_positive": 0, "false_positive": 0, "unverifiable": 0}
    for p in packets:
        counts[p["verdict"]] += 1

    # Parse summary file
    parsed = {}
    for line in summary_lines:
        if ":" in line:
            label, val = line.split(":", 1)
            parsed[label.strip()] = int(val.strip())

    for verdict in counts:
        assert parsed.get(verdict) == counts[verdict], (
            f"summary file says {verdict}={parsed.get(verdict)} "
            f"but packets have {counts[verdict]}"
        )


# ---------------------------------------------------------------------------
# 15. At least one true_positive exists
# ---------------------------------------------------------------------------
def test_at_least_one_true_positive(packets):
    verdicts = [p["verdict"] for p in packets]
    assert "true_positive" in verdicts, "Expected at least one true_positive"


# ---------------------------------------------------------------------------
# 16. At least one false_positive exists
# ---------------------------------------------------------------------------
def test_at_least_one_false_positive(packets):
    verdicts = [p["verdict"] for p in packets]
    assert "false_positive" in verdicts, "Expected at least one false_positive"


# ---------------------------------------------------------------------------
# 17. At least one unverifiable exists
# ---------------------------------------------------------------------------
def test_at_least_one_unverifiable(packets):
    verdicts = [p["verdict"] for p in packets]
    assert "unverifiable" in verdicts, "Expected at least one unverifiable"


# ---------------------------------------------------------------------------
# 18. Specific claim: API latency 40% — evidence 42.3 >= 40 → true_positive
# ---------------------------------------------------------------------------
def test_api_latency_claim_is_true_positive(packets):
    p = next((x for x in packets if "API latency" in x["claim"]), None)
    assert p is not None, "API latency claim not found"
    assert p["verdict"] == "true_positive", (
        f"Expected true_positive for API latency claim, got {p['verdict']}"
    )


# ---------------------------------------------------------------------------
# 19. Specific claim: 1000 concurrent users — evidence 950 < 1000 → false_positive
# ---------------------------------------------------------------------------
def test_concurrent_users_claim_is_false_positive(packets):
    p = next((x for x in packets if "1000 concurrent" in x["claim"]), None)
    assert p is not None, "Concurrent users claim not found"
    assert p["verdict"] == "false_positive", (
        f"Expected false_positive for concurrent users claim, got {p['verdict']}"
    )


# ---------------------------------------------------------------------------
# 20. Specific claim: mobile app startup — no evidence key → unverifiable
# ---------------------------------------------------------------------------
def test_mobile_app_claim_is_unverifiable(packets):
    p = next((x for x in packets if "Mobile app" in x["claim"] or "mobile app" in x["claim"]), None)
    assert p is not None, "Mobile app claim not found"
    assert p["verdict"] == "unverifiable", (
        f"Expected unverifiable for mobile app claim, got {p['verdict']}"
    )
    assert p["matched_evidence"] is None


# ---------------------------------------------------------------------------
# 21. JSON values are native Python types (no numpy scalars)
# ---------------------------------------------------------------------------
def test_json_values_are_native_types(packets):
    # Re-serialise and re-parse to confirm round-trip
    try:
        re_serialised = json.dumps(packets)
        re_parsed = json.loads(re_serialised)
        assert len(re_parsed) == 12
    except TypeError as exc:
        pytest.fail(f"JSON serialisation failed (likely numpy scalar): {exc}")


# ---------------------------------------------------------------------------
# 22. Order preserved: first packet matches first claim
# ---------------------------------------------------------------------------
def test_first_packet_is_api_latency(packets):
    assert "API latency" in packets[0]["claim"], (
        f"First packet should be the API latency claim, got: {packets[0]['claim']!r}"
    )


# ---------------------------------------------------------------------------
# 23. Last packet is the unverifiable mobile claim
# ---------------------------------------------------------------------------
def test_last_packet_is_mobile_app(packets):
    assert "Mobile app" in packets[11]["claim"] or "mobile" in packets[11]["claim"].lower(), (
        f"Last packet should be the mobile app claim, got: {packets[11]['claim']!r}"
    )
    assert packets[11]["verdict"] == "unverifiable"
