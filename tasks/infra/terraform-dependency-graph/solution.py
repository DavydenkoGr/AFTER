import duckdb
import json
import sys
import re
from collections import defaultdict, deque

# ── 1. Load CSVs into DuckDB ─────────────────────────────────────────────────
con = duckdb.connect()
con.execute("CREATE TABLE modules AS SELECT * FROM read_csv_auto('../environment/data/modules.csv')")
con.execute("CREATE TABLE module_inputs AS SELECT * FROM read_csv_auto('../environment/data/module_inputs.csv')")
con.execute("CREATE TABLE module_outputs AS SELECT * FROM read_csv_auto('../environment/data/module_outputs.csv')")

# ── 2. Fetch all data ────────────────────────────────────────────────────────
modules_rows = con.execute(
    "SELECT module_id, module_name, description FROM modules ORDER BY module_name"
).fetchall()

inputs_rows = con.execute(
    "SELECT module_id, variable_name, source_ref FROM module_inputs"
).fetchall()

outputs_rows = con.execute(
    "SELECT module_id, output_name, description FROM module_outputs"
).fetchall()

# Build lookup structures
name_to_id = {row[1]: row[0] for row in modules_rows}
id_to_name = {row[0]: row[1] for row in modules_rows}
id_to_desc = {row[0]: row[2] for row in modules_rows}

# inputs and outputs per module_id
mod_inputs = defaultdict(list)   # module_id -> [variable_name, ...]
mod_outputs = defaultdict(set)   # module_id -> {output_name, ...}

for mid, vname, _ in inputs_rows:
    mod_inputs[mid].append(vname)

for mid, oname, _ in outputs_rows:
    mod_outputs[mid].add(oname)

# ── 3. Build dependency edges ────────────────────────────────────────────────
# edge: from_module_name -> to_module_name, via list of "var <- module.X.Y"
MODULE_REF_RE = re.compile(r'^module\.([^.]+)\.([^.]+)$')

# edges_map: (from_name, to_name) -> ["var_name <- module.from.output", ...]
edges_map = defaultdict(list)

for mid, vname, source_ref in inputs_rows:
    m = MODULE_REF_RE.match(str(source_ref).strip())
    if not m:
        continue
    ref_module_name, ref_output_name = m.group(1), m.group(2)
    # Resolve ref_module_name to an id
    if ref_module_name not in name_to_id:
        continue
    ref_mid = name_to_id[ref_module_name]
    # Confirm output exists
    if ref_output_name not in mod_outputs[ref_mid]:
        continue
    # Add edge: ref_module_name -> id_to_name[mid]
    to_name = id_to_name[mid]
    via_str = f"{vname} <- module.{ref_module_name}.{ref_output_name}"
    edges_map[(ref_module_name, to_name)].append(via_str)

# ── 4. Validate DAG (cycle detection via Kahn's algorithm) ───────────────────
all_module_names = sorted(name_to_id.keys())

# Build adjacency and in-degree
adj = defaultdict(set)       # from -> {to}
in_degree = {n: 0 for n in all_module_names}

for (frm, to) in edges_map:
    if to not in adj[frm]:
        adj[frm].add(to)
        in_degree[to] += 1

queue = deque(sorted([n for n in all_module_names if in_degree[n] == 0]))
visited_order = []

while queue:
    node = queue.popleft()
    visited_order.append(node)
    for neighbor in sorted(adj[node]):
        in_degree[neighbor] -= 1
        if in_degree[neighbor] == 0:
            queue.append(neighbor)
    # Re-sort queue for determinism
    queue = deque(sorted(queue))

if len(visited_order) != len(all_module_names):
    cycle_nodes = [n for n in all_module_names if in_degree[n] > 0]
    print(
        f"ERROR: Cycle detected in dependency graph involving modules: {sorted(cycle_nodes)}",
        file=sys.stderr
    )
    sys.exit(1)

# ── 5. Build depends_on per module ───────────────────────────────────────────
depends_on = defaultdict(set)  # module_name -> {dep_module_name}
for (frm, to) in edges_map:
    depends_on[to].add(frm)

# ── 6. Compute execution stages (topological level assignment) ───────────────
stage_of = {}  # module_name -> stage (1-based)

for name in visited_order:
    if not depends_on[name]:
        stage_of[name] = 1
    else:
        stage_of[name] = max(stage_of[dep] for dep in depends_on[name]) + 1

max_stage = max(stage_of.values()) if stage_of else 0
stages = []
for s in range(1, max_stage + 1):
    mods_in_stage = sorted([n for n, st in stage_of.items() if st == s])
    stages.append({"stage": s, "modules": mods_in_stage})

# ── 7. Build dependency_graph.json ───────────────────────────────────────────
modules_list = []
for mid, mname, mdesc in modules_rows:
    modules_list.append({
        "module_id": mid,
        "module_name": mname,
        "description": mdesc,
        "inputs": sorted(mod_inputs.get(mid, [])),
        "outputs": sorted(mod_outputs.get(mid, [])),
        "depends_on": sorted(depends_on.get(mname, [])),
    })

edges_list = []
for (frm, to) in sorted(edges_map.keys()):
    edges_list.append({
        "from": frm,
        "to": to,
        "via": sorted(edges_map[(frm, to)]),
    })

total_inputs = sum(len(v) for v in mod_inputs.values())
total_outputs = sum(len(v) for v in mod_outputs.values())

graph = {
    "modules": modules_list,
    "edges": edges_list,
    "summary": {
        "total_modules": len(modules_rows),
        "total_edges": len(edges_list),
        "total_inputs": total_inputs,
        "total_outputs": total_outputs,
    },
}

with open("dependency_graph.json", "w") as f:
    json.dump(graph, f, indent=2)
print("Written dependency_graph.json")

# ── 8. Build execution_plan.yml ───────────────────────────────────────────────
# Manual YAML serialization to avoid requiring PyYAML
def to_yaml(stages):
    lines = ["stages:"]
    for stage in stages:
        lines.append(f"  - stage: {stage['stage']}")
        lines.append("    modules:")
        for mod in stage["modules"]:
            lines.append(f"      - {mod}")
    return "\n".join(lines) + "\n"

yaml_content = to_yaml(stages)
with open("execution_plan.yml", "w") as f:
    f.write(yaml_content)
print("Written execution_plan.yml")
