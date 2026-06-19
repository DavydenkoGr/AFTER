---
license: apache-2.0
language:
  - en
pretty_name: AFTER
viewer: false
tags:
  - benchmark
  - agents
  - skill-evolution
  - evaluation
  - software-engineering
  - data-science
  - data-engineering
  - infrastructure
  - generative-ai
  - project-management
---

<div align="center">

# AFTER

### A Benchmark for Skill Evolution Frameworks

**Measuring whether agents can improve reusable skills, and whether those
improvements transfer across roles, tasks, and execution contexts.**

<br>

[![Release](https://img.shields.io/badge/release-test_split-111827?style=for-the-badge)](#-benchmark-at-a-glance)
[![Tasks](https://img.shields.io/badge/tasks-382-2563eb?style=for-the-badge)](#-benchmark-at-a-glance)
[![Skills](https://img.shields.io/badge/skills-22-059669?style=for-the-badge)](#-skill-and-task-design)
[![Roles](https://img.shields.io/badge/roles-6-d97706?style=for-the-badge)](#-benchmark-at-a-glance)
[![arXiv](https://img.shields.io/badge/arXiv-2606.23127-7c3aed?style=for-the-badge)](https://arxiv.org/abs/2606.23127)
[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-Dataset-FFD21E?style=for-the-badge)](https://huggingface.co/datasets/DavydenkoGr/AFTER)

<br>


</div>

---

## 📄 Abstract

AFTER is a benchmark for studying **skill evolution**: the ability of an
agentic framework to revise, specialize, and reuse skill instructions after
observing task experience. Unlike task-only evaluation, AFTER separates the
problem into reusable skills, role-specific work surfaces, hidden oracle
assets, and held-out tasks. This makes it possible to ask not only whether a
system solves a task, but whether the resulting skill improvement generalizes.

AFTER spans software engineering, infrastructure, data engineering, data
science, generative AI, and project-management workflows. Each task follows a strict
visibility boundary: the agent receives only the instruction, generated input
data, and an output directory; verifiers, reference solutions, generators, and
provenance files remain oracle-side.

<div align="center">
  <img src="assets/bench_overview.png" alt="AFTER benchmark overview" width="100%">
  <br>
  <sub><b>AFTER overview.</b> <b>(a)</b> Role–skill matrix spanning six
  roles and five capability areas; red borders mark skills shared across four roles.
  <b>(b)</b> Task sources: 56 adapted and 326 newly designed tasks.
  <b>(c)</b> Single- vs. multi-skill task distribution by role.
  <b>(d)</b> Transfer evaluation across tasks, roles, and models.
  <b>(e)</b> Cross-role transfer and role-specific skill specialization.</sub>
</div>

## 🔭 Paper

> **Paper:** [arXiv:2606.23127](https://arxiv.org/abs/2606.23127)

## 📊 Benchmark at a Glance

| Axis | Full benchmark |
|---|---:|
| Tasks | `382` |
| Roles | `de`, `ds`, `genai`, `infra`, `pm`, `swe` |
| Skills | `22` |
| Multi-skill tasks | `64` (`38` two-skill / `26` three-skill) |
| Difficulty mix | `165` easy / `126` medium / `73` hard / `18` extra-hard |

**Tasks per role**

```text
🟦 de     ██████████████████████████  74
🟩 ds     █████████████████████████   71
🟧 swe    ████████████████████████    67
🟪 genai  ███████████████████████     66
🟥 infra  ███████████████████         53
🟨 pm     ██████████████████          51
```

## 🔁 What AFTER Measures

AFTER evaluates evolution methods rather than isolated task-solving ability.
The benchmark is designed around three questions:

1. **Can a framework improve a skill?**  
   A skill is a reusable instruction body, such as `pdf`, `terraform`,
   `validation`, `rag`, or `refactoring`.

2. **Does the improvement transfer?**  
   Evaluation can compare same-role transfer, cross-role transfer, and
   performance under different models or replay conditions.

3. **Does the method preserve task boundaries?**  
   Agents operate only on visible inputs and must write scored artifacts to
   `output/`; oracle files remain outside the agent-visible surface.

## 🧩 Skill and Task Design

AFTER covers 22 skill surfaces:

```text
api              docx             migrations       prompting        testing
configs          evaluation       model_training   rag              transactions
containers       factchecking     pdf              refactoring      validation
debugging        pipelines        pptx             sql              xlsx
statistics       terraform
```

Each task declares its role and required skills in `task.toml`, while
`tasks/manifest.json` provides the split and inclusion metadata used by
evaluation runners.

## 🗂 Repository Layout

```text
skills/
├── SKILL_MATRIX.md       # role x skill coverage
├── sources.json          # per-skill provenance
└── {topic}/SKILL.md      # reusable skill body

tasks/
├── manifest.json         # task_id, role, skills, split, included
├── sources.json          # task provenance and upstream URL
└── {role}/{task_id}/     # flat per-role task layout
```

Each task directory follows the same contract:

```text
tasks/{role}/{task_id}/
├── instruction.md        👁 agent-visible prompt
├── environment/data/     👁 agent-visible generated inputs
├── output/               👁 agent writes scored artifacts here
├── task.toml             🔒 task schema and skill metadata
├── data_generator.py     🔒 oracle-side input generator
├── solve.sh              🔒 oracle-side reference invocation
├── solution.py           🔒 oracle-side reference solver
├── tests/                🔒 oracle-side verifier
└── source_artifacts/     🔒 provenance for upstream-derived tasks
```

The agent-visible surface is intentionally small:

```text
instruction.md
environment/
output/
```

Everything else is oracle territory.

## ⚡ Quick Start

Install the full active dependency set:

```bash
pip install -r requirements.txt
```

Or install a role-specific slice:

```bash
pip install -r requirements-pm.txt
```

Run a single reference task:

```bash
TASK=tasks/pm/edit-pdf
cd "$TASK"

python data_generator.py
bash solve.sh
pytest tests/
```

## 🧪 Evaluation Protocol

An evolution runner should use `tasks/manifest.json` as the source of truth.
For each included task:

1. Load `task.toml` to identify the role and required skills.
2. Inline the corresponding `skills/{topic}/SKILL.md` bodies into the agent
   context.
3. Provide only `instruction.md`, `environment/`, and `output/` to the agent.
4. Require all submitted artifacts to be written under `output/`.
5. Score with the task verifier in `tests/`.

This layout supports both direct task evaluation and skill-evolution studies
where a method updates skill bodies between episodes.

## 🎯 Intended Use

AFTER is intended for research on agentic skill acquisition, prompt and tool
instruction evolution, cross-domain transfer, and benchmarked workflow
automation. It is not intended as a model leaderboard by itself; the core unit
of comparison is the **evolution method** and its resulting skill library.

## 📑 Citation

```bibtex
@misc{belikova2026managingproceduralmemoryllm,
      title={Managing Procedural Memory in LLM Agents: Control, Adaptation, and Evaluation}, 
      author={Julia Belikova and Rauf Parchiev and Evgeny Egorov and Grigorii Davydenko and Gleb Gusev and Andrey Savchenko and Maksim Makarenko},
      year={2026},
      eprint={2606.23127},
      archivePrefix={arXiv},
      primaryClass={cs.AI},
      url={https://arxiv.org/abs/2606.23127}, 
}
```

## 📜 License

See [`LICENSE`](LICENSE).
