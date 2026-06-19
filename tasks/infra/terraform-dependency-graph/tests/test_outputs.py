import json
import re
from pathlib import Path
from collections import defaultdict


def load_graph():
    with open("output/dependency_graph.json") as f:
        return json.load(f)


def load_plan_text():
    with open("output/execution_plan.yml") as f:
        return f.read()


def parse_plan_yaml(text):
    """Simple parser for the execution_plan.yml format."""
    stages = []
    current_stage = None
    in_modules = False
    for line in text.splitlines():
        stage_match = re.match(r'\s*-\s*stage:\s*(\d+)', line)
        if stage_match:
            current_stage = {"stage": int(stage_match.group(1)), "modules": []}
            stages.append(current_stage)
            in_modules = False
            continue
        if re.match(r'\s*modules:', line):
            in_modules = True
            continue
        mod_match = re.match(r'\s*-\s+(\S+)', line)
        if mod_match and in_modules and current_stage is not None:
            current_stage["modules"].append(mod_match.group(1))
    return stages


def test_output_files_exist():
    assert Path("output/dependency_graph.json").exists(), "dependency_graph.json not found"
    assert Path("output/execution_plan.yml").exists(), "execution_plan.yml not found"


def test_graph_json_valid():
    graph = load_graph()
    assert isinstance(graph, dict)
    assert "modules" in graph
    assert "edges" in graph
    assert "summary" in graph


def test_graph_total_modules():
    graph = load_graph()
    assert graph["summary"]["total_modules"] == 8


def test_graph_modules_sorted_by_name():
    graph = load_graph()
    names = [m["module_name"] for m in graph["modules"]]
    assert names == sorted(names), f"Modules not sorted: {names}"


def test_graph_module_fields_present():
    graph = load_graph()
    for mod in graph["modules"]:
        assert "module_id" in mod
        assert "module_name" in mod
        assert "description" in mod
        assert "inputs" in mod
        assert "outputs" in mod
        assert "depends_on" in mod


def test_graph_inputs_sorted():
    graph = load_graph()
    for mod in graph["modules"]:
        assert mod["inputs"] == sorted(mod["inputs"]), (
            f"Inputs not sorted for {mod['module_name']}: {mod['inputs']}"
        )


def test_graph_outputs_sorted():
    graph = load_graph()
    for mod in graph["modules"]:
        assert mod["outputs"] == sorted(mod["outputs"]), (
            f"Outputs not sorted for {mod['module_name']}: {mod['outputs']}"
        )


def test_graph_depends_on_sorted():
    graph = load_graph()
    for mod in graph["modules"]:
        assert mod["depends_on"] == sorted(mod["depends_on"]), (
            f"depends_on not sorted for {mod['module_name']}: {mod['depends_on']}"
        )


def test_networking_has_no_dependencies():
    graph = load_graph()
    net = next(m for m in graph["modules"] if m["module_name"] == "networking")
    assert net["depends_on"] == [], f"networking should have no deps, got {net['depends_on']}"


def test_security_groups_depends_on_networking():
    graph = load_graph()
    sg = next(m for m in graph["modules"] if m["module_name"] == "security_groups")
    assert "networking" in sg["depends_on"]


def test_database_depends_on_networking_and_security_groups():
    graph = load_graph()
    db = next(m for m in graph["modules"] if m["module_name"] == "database")
    assert "networking" in db["depends_on"]
    assert "security_groups" in db["depends_on"]


def test_monitoring_depends_on_compute_lb_database():
    graph = load_graph()
    mon = next(m for m in graph["modules"] if m["module_name"] == "monitoring")
    assert "compute" in mon["depends_on"]
    assert "load_balancer" in mon["depends_on"]
    assert "database" in mon["depends_on"]


def test_unresolvable_ref_ignored():
    """module.nonexistent.some_output should not create an edge."""
    graph = load_graph()
    for edge in graph["edges"]:
        assert edge["from"] != "nonexistent", "Unresolvable ref should be ignored"


def test_edges_sorted_by_from_to():
    graph = load_graph()
    edges = graph["edges"]
    keys = [(e["from"], e["to"]) for e in edges]
    assert keys == sorted(keys), f"Edges not sorted: {keys}"


def test_edges_via_sorted():
    graph = load_graph()
    for edge in graph["edges"]:
        assert edge["via"] == sorted(edge["via"]), (
            f"via not sorted for edge {edge['from']}->{edge['to']}: {edge['via']}"
        )


def test_via_format():
    """Each via entry must match '<var> <- module.<from>.<output>'."""
    graph = load_graph()
    pattern = re.compile(r'^\S+ <- module\.\S+\.\S+$')
    for edge in graph["edges"]:
        for via in edge["via"]:
            assert pattern.match(via), f"via entry has wrong format: {via!r}"


def test_summary_counts():
    graph = load_graph()
    s = graph["summary"]
    assert s["total_modules"] == len(graph["modules"])
    assert s["total_edges"] == len(graph["edges"])
    # total_inputs and total_outputs should be positive integers
    assert isinstance(s["total_inputs"], int) and s["total_inputs"] > 0
    assert isinstance(s["total_outputs"], int) and s["total_outputs"] > 0


def test_execution_plan_valid_yaml_structure():
    text = load_plan_text()
    assert text.strip().startswith("stages:"), "YAML must start with 'stages:'"
    stages = parse_plan_yaml(text)
    assert len(stages) > 0, "No stages found in execution_plan.yml"


def test_execution_plan_stage_numbers_sequential():
    text = load_plan_text()
    stages = parse_plan_yaml(text)
    for i, stage in enumerate(stages, start=1):
        assert stage["stage"] == i, f"Stage numbers not sequential: {[s['stage'] for s in stages]}"


def test_execution_plan_stage1_has_no_deps():
    """All modules in stage 1 must have no dependencies."""
    graph = load_graph()
    text = load_plan_text()
    stages = parse_plan_yaml(text)
    dep_map = {m["module_name"]: m["depends_on"] for m in graph["modules"]}
    stage1_mods = stages[0]["modules"]
    for mod in stage1_mods:
        assert dep_map[mod] == [], f"{mod} in stage 1 but has deps: {dep_map[mod]}"


def test_execution_plan_all_modules_covered():
    graph = load_graph()
    text = load_plan_text()
    stages = parse_plan_yaml(text)
    all_in_plan = set()
    for stage in stages:
        all_in_plan.update(stage["modules"])
    all_in_graph = {m["module_name"] for m in graph["modules"]}
    assert all_in_plan == all_in_graph, (
        f"Modules in plan: {all_in_plan} != modules in graph: {all_in_graph}"
    )


def test_execution_plan_modules_sorted_within_stage():
    text = load_plan_text()
    stages = parse_plan_yaml(text)
    for stage in stages:
        assert stage["modules"] == sorted(stage["modules"]), (
            f"Stage {stage['stage']} modules not sorted: {stage['modules']}"
        )


def test_execution_plan_dependency_ordering():
    """For every edge A->B, stage(A) < stage(B)."""
    graph = load_graph()
    text = load_plan_text()
    stages = parse_plan_yaml(text)
    stage_of = {}
    for stage in stages:
        for mod in stage["modules"]:
            stage_of[mod] = stage["stage"]
    for edge in graph["edges"]:
        frm, to = edge["from"], edge["to"]
        assert stage_of[frm] < stage_of[to], (
            f"Edge {frm}->{to}: stage({frm})={stage_of[frm]} >= stage({to})={stage_of[to]}"
        )


def test_networking_in_stage_1():
    text = load_plan_text()
    stages = parse_plan_yaml(text)
    stage1 = stages[0]["modules"]
    assert "networking" in stage1, f"networking should be in stage 1, got {stage1}"


def test_monitoring_in_last_stage():
    """monitoring depends on compute, load_balancer, database — should be in the last stage."""
    text = load_plan_text()
    stages = parse_plan_yaml(text)
    last_stage = stages[-1]["modules"]
    assert "monitoring" in last_stage, f"monitoring should be in last stage, got {last_stage}"


def test_json_indentation():
    """JSON file must use 2-space indentation."""
    content = Path("output/dependency_graph.json").read_text()
    lines = content.splitlines()
    # Find a line that should be indented (e.g., a key inside an object)
    indented = [l for l in lines if l.startswith("  ") and not l.startswith("   ")]
    assert len(indented) > 0, "Expected 2-space indented lines in JSON"
    # Ensure no 4-space-only indentation at the top level
    four_space = [l for l in lines if l.startswith("    ") and not l.startswith("      ")]
    # 4-space lines are fine (nested), just verify 2-space lines also exist
    assert len(indented) > 0
