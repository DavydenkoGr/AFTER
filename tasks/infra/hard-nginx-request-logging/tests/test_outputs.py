from __future__ import annotations

import csv
import importlib.util
import json
import math
import re
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "environment" / "data"
OUT = ROOT / "output"
REPO = DATA / "repo"


def file_name(stem: str, extension: str) -> str:
    return stem + "." + extension


VALIDATION_FILE = file_name("validation_result", "json")
EXPECTED_OUTPUTS = ['output/benchmark-site.conf', 'output/validation_result.json', 'output/routing_audit.json']


@pytest.fixture(scope="session", autouse=True)
def run_solution():
    pass


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def manifest() -> dict:
    return load_json(DATA / file_name("task_manifest", "json"))


def truth() -> dict:
    return load_json(ROOT / file_name("tests/.ground_truth_distilled", "json"))


def import_module(rel: str, name: str = "candidate"):
    spec = importlib.util.spec_from_file_location(name, DATA / rel)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def test_required_output_artifacts_exist():
    for rel in EXPECTED_OUTPUTS:
        path = ROOT / rel
        assert path.exists(), f"missing expected artifact: {rel}"
        assert path.stat().st_size > 0, f"empty expected artifact: {rel}"


def test_source_manifest_is_distilled_and_aligned():
    cfg = manifest()
    gt = truth()
    assert cfg["task_id"]
    assert cfg["kind"]
    assert cfg["expected_outputs"] == EXPECTED_OUTPUTS
    assert isinstance(gt, dict) and gt


def test_distilled_task_invariant():
    cfg = manifest()
    gt = truth()
    kind = cfg["kind"]
    if kind == "recommender_map":
        check_recommender(gt)
    elif kind == "detection_iou":
        check_detection(gt)
    elif kind == "preference_logloss":
        check_preference(gt)
    elif kind == "quest_spearman":
        check_quest(gt)
    elif kind == "qa_exact":
        check_qa_exact(gt)
    elif kind == "qa_short_long":
        check_qa_short_long(gt)
    elif kind == "runtime_patch":
        check_runtime_patch(gt)
    elif kind == "rl_recipe":
        check_rl_recipe(gt)
    elif kind == "monitor_rules":
        check_monitor_rules(gt)
    elif kind == "config_json":
        check_config_json(gt)
    elif kind == "nginx_config":
        check_nginx_config(gt)
    elif kind == "cython_build":
        check_cython_build(gt)
    elif kind == "maven_build":
        check_maven_build(gt)
    else:
        raise AssertionError(f"unknown kind: {kind}")


def average_precision(predicted: list[str], actual: list[str], k: int) -> float:
    hits = 0
    total = 0.0
    actual_set = set(actual)
    for rank, item in enumerate(predicted[:k], start=1):
        if item in actual_set:
            hits += 1
            total += hits / rank
    return total / min(len(actual_set), k)


def check_recommender(gt: dict) -> None:
    rows = read_csv(OUT / file_name("recommendations", "csv"))
    assert {"customer_id", "recommendations"}.issubset(rows[0])
    by_customer = {row["customer_id"]: row["recommendations"].split() for row in rows}
    assert set(by_customer) == set(gt["purchases"])
    valid = set(gt["valid_articles"])
    scores = []
    for customer_id, recs in by_customer.items():
        assert len(recs) == gt["k"]
        assert len(set(recs)) == len(recs)
        assert set(recs) <= valid
        scores.append(average_precision(recs, gt["purchases"][customer_id], gt["k"]))
    assert sum(scores) / len(scores) >= gt["min_map"]


def box_iou(a: dict, b: dict) -> float:
    def interval(center, size):
        return center - size / 2, center + size / 2
    overlap = 1.0
    volume_a = a["w"] * a["l"] * a["h"]
    volume_b = b["w"] * b["l"] * b["h"]
    inter_volume = 1.0
    for axis, size_key in [("x", "w"), ("y", "l"), ("z", "h")]:
        a0, a1 = interval(float(a[axis]), float(a[size_key]))
        b0, b1 = interval(float(b[axis]), float(b[size_key]))
        part = max(0.0, min(a1, b1) - max(a0, b0))
        overlap *= part
        inter_volume *= part
    if overlap <= 0:
        return 0.0
    return inter_volume / (volume_a + volume_b - inter_volume)


def check_detection(gt: dict) -> None:
    rows = read_csv(OUT / file_name("detections", "csv"))
    assert {"frame_id", "label", "x", "y", "z", "w", "l", "h", "score"}.issubset(rows[0])
    for row in rows:
        for key in ["x", "y", "z", "w", "l", "h", "score"]:
            row[key] = float(row[key])
    for expected in gt["detections"]:
        candidates = [
            row for row in rows
            if row["frame_id"] == expected["frame_id"] and row["label"] == expected["label"] and row["score"] >= 0.5
        ]
        assert candidates, f"missing detection for {expected['frame_id']} {expected['label']}"
        assert max(box_iou(row, expected) for row in candidates) >= gt["min_iou"]


def check_preference(gt: dict) -> None:
    rows = read_csv(OUT / file_name("preference_predictions", "csv"))
    labels = {row["id"]: row["label"] for row in gt["labels"]}
    losses = []
    for row in rows:
        probs = {key: float(row[f"p_{key}"]) for key in ["model_a", "model_b", "tie"]}
        assert all(0.0 <= value <= 1.0 for value in probs.values())
        assert abs(sum(probs.values()) - 1.0) <= 1e-6
        losses.append(-math.log(max(probs[labels[row["id"]]], 1e-12)))
    assert set(labels) == {row["id"] for row in rows}
    assert sum(losses) / len(losses) <= gt["max_logloss"]


def ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda idx: values[idx])
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        rank = (i + j + 2) / 2
        for pos in range(i, j + 1):
            result[order[pos]] = rank
        i = j + 1
    return result


def spearman(a: list[float], b: list[float]) -> float:
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    da = math.sqrt(sum((x - ma) ** 2 for x in ra))
    db = math.sqrt(sum((y - mb) ** 2 for y in rb))
    return num / (da * db)


def check_quest(gt: dict) -> None:
    rows = read_csv(OUT / file_name("quest_predictions", "csv"))
    by_id = {row["id"]: row for row in rows}
    assert set(by_id) == set(gt["targets"])
    correlations = []
    for target in gt["target_names"]:
        pred = [float(by_id[row_id][target]) for row_id in sorted(gt["targets"])]
        actual = [float(gt["targets"][row_id][target]) for row_id in sorted(gt["targets"])]
        correlations.append(spearman(pred, actual))
    assert sum(correlations) / len(correlations) >= gt["min_mean_spearman"]


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def check_qa_exact(gt: dict) -> None:
    rows = read_csv(OUT / file_name("answers", "csv"))
    answers = {row["id"]: normalize_text(row["answer_text"]) for row in rows}
    assert set(answers) == set(gt["answers"])
    for row_id, expected in gt["answers"].items():
        assert answers[row_id] == normalize_text(expected)


def check_qa_short_long(gt: dict) -> None:
    rows = read_csv(OUT / file_name("answers", "csv"))
    answers = {row["id"]: row for row in rows}
    assert set(answers) == set(gt["answers"])
    for row_id, expected in gt["answers"].items():
        assert normalize_text(answers[row_id]["short_answer"]) == normalize_text(expected["short_answer"])
        assert normalize_text(answers[row_id]["long_answer"]) == normalize_text(expected["long_answer"])


def check_runtime_patch(gt: dict) -> None:
    module = import_module("repo/trainer.py", "trainer")
    result = module.train_epoch(gt["sample_records"])
    assert result["token_ids"] == gt["expected_token_ids"]
    assert result["operation_count"] <= gt["max_operations"]
    assert result["loss"] == gt["expected_loss"]
    report = load_json(OUT / VALIDATION_FILE)
    assert report["status"] == "patched"


def check_rl_recipe(gt: dict) -> None:
    module = import_module("repo/recipe.py", "recipe")
    cfg = module.build_training_recipe()
    assert cfg["sft_epochs"] >= 2
    assert cfg["preference_pairs"] >= gt["min_preference_pairs"]
    assert 0.05 <= cfg["kl_penalty"] <= 0.2
    assert cfg["reward_weights"]["helpfulness"] > cfg["reward_weights"]["verbosity"]
    assert module.simulate_win_rate(cfg) >= gt["min_win_rate"]
    report = load_json(OUT / VALIDATION_FILE)
    assert report["status"] == "patched"


def check_monitor_rules(gt: dict) -> None:
    rules = load_json(DATA / file_name("monitoring_rules", "json"))
    plan = load_json(OUT / file_name("remediation_plan", "json"))
    assert rules["service"] == gt["service"]
    alert = rules["alerts"][0]
    assert alert["metric"] == gt["metric"]
    assert alert["threshold"] <= gt["target_threshold"]
    assert alert["for_minutes"] >= gt["min_window_minutes"]
    assert gt["root_cause"] in plan["root_cause"]
    assert gt["required_action"] in " ".join(plan["actions"])
    assert plan["estimated_after_p95_ms"] <= gt["target_threshold"]


def check_config_json(gt: dict) -> None:
    cfg = load_json(DATA / gt["config_path"])
    for key, value in gt["required_config"].items():
        assert cfg.get(key) == value
    diagnosis = load_json(OUT / file_name("diagnosis", "json"))
    assert gt["root_cause"] in diagnosis["root_cause"]
    assert diagnosis["status"] == "fixed"


def check_nginx_config(gt: dict) -> None:
    conf = (OUT / "benchmark-site.conf").read_text(encoding="utf-8")
    profile = load_json(REPO / file_name("traffic_profile", "json"))
    assert "log_format benchmark_json" in conf
    assert "$request_time" in conf and "$upstream_response_time" in conf
    assert "limit_req_zone" in conf and "limit_req zone=benchmark" in conf
    assert "error_page 404 /404.html" in conf
    assert "location = /404.html" in conf
    # Connection limiter must use a configured zone and be bounded by
    # traffic_profile.max_connections_per_ip.
    assert "limit_conn_zone" in conf, "limit_conn_zone directive missing"
    max_conns = profile["max_connections_per_ip"]
    conn_match = re.search(r"\blimit_conn\s+\S+\s+(\d+)\b", conf)
    assert conn_match, "limit_conn <zone> <N> directive missing"
    assert int(conn_match.group(1)) <= max_conns, (
        f"limit_conn value {conn_match.group(1)} exceeds "
        f"traffic_profile.max_connections_per_ip={max_conns}"
    )
    # Request-id propagation: a `map $http_x_request_id $VAR { ... }`
    # block must exist, that VAR must appear in the access log format,
    # and an `add_header X-Request-Id $VAR always` must use the same VAR.
    map_match = re.search(
        r"map\s+\$http_x_request_id\s+\$(\w+)\s*\{", conf
    )
    assert map_match, (
        "map $http_x_request_id $<var> {...} block missing — "
        "request-id propagation not wired"
    )
    request_id_var = map_match.group(1)
    assert f'"request_id":"${request_id_var}"' in conf, (
        f"log_format must reference the propagated request-id variable "
        f"${request_id_var} in a 'request_id' JSON field"
    )
    assert re.search(
        rf"add_header\s+X-Request-Id\s+\${request_id_var}\s+always",
        conf,
    ), (
        f"add_header X-Request-Id ${request_id_var} always missing in "
        f"the proxied location — response-side request-id propagation absent"
    )
    # Health endpoint must be served from a dedicated location = <path>
    # block (taken from traffic_profile.health_path).
    health_path = profile["health_path"]
    assert f"location = {health_path}" in conf, (
        f"location = {health_path} block missing for the health endpoint"
    )
    report = load_json(OUT / VALIDATION_FILE)
    assert report["status"] == "patched"
    assert "request id propagation" in report["added_controls"]
    audit = load_json(OUT / file_name("routing_audit", "json"))
    assert audit == gt["routing_audit"]


def check_cython_build(gt: dict) -> None:
    pyproject = (DATA / "repo" / file_name("pyproject", "toml")).read_text(encoding="utf-8")
    cython = (DATA / "repo/src/pyknotid/spacecurves.pyx").read_text(encoding="utf-8")
    assert "Cython>=3.0" in pyproject
    assert "numpy>=2.0" in pyproject
    assert not re.search(r"\bnp\.(int|float)\b", cython)
    assert "Py_ssize_t" in cython
    assert load_json(OUT / VALIDATION_FILE)["status"] == "patched"


def check_maven_build(gt: dict) -> None:
    pom = (DATA / "repo/pom.xml").read_text(encoding="utf-8")
    assert gt["required_plugin"] in pom
    assert gt["required_version"] in pom
    assert "skipTests>true" not in pom
    report = load_json(OUT / file_name("build_fix_report", "json"))
    assert report["status"] == "fixed"
    assert gt["failure_signature"] in report["fixed_failure"]
