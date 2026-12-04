# Knowledge-first task execution

MauForma is an Agent Skill, not a standalone Agent. SKILL.md retains user authority, permission and design acceptance contracts. The dependency-free Python engine compiles domain node metadata to a deterministic index, retrieves metadata, chooses an explicit preset and inserts authorized selected modules. A host Agent executes steps and provides honest evidence. Initial templates are linear dependency DAGs; this release does not spawn parallel Agents or enforce host tool actions. No server, graph database, vector index or installation is required.

## 1. Task-level retrieval

Create a task JSON in the target project's scratch/work area (never a log in this Skill). Example:

```json
{"template":"page-refinement","query":"Improve this existing data view and assess optical glass","framework":"react","mode":"Operate","signals":["layout","optics"],"permissions":["optics"],"selected":[],"observed":[],"excluded":[]}
```

Run `python3 /path/to/MauForma/engine/mauforma.py search TASK.json`. Confirm signals from source or user; the query only generates hints. Permission is explicit/inherited/delegated authorization, not a keyword. Candidates are not selections. After a real design decision, set selected to IDs such as capability.optics only when appropriate. For an existing observed capability use observed instead of selected (including review-only tasks). Decline unused effects. Select the correct template: product-creation, page-creation, product-redesign, page-refinement, component-engineering, motion-engineering, visual-engineering, design-audit, localized-fix, reference-fidelity. The task-level result lists rules, candidates, blocked topics, actual product obligations and separate repository checks.

## 2. Plan and execute

```sh
python3 engine/mauforma.py plan TASK.json > PLAN.json
python3 engine/mauforma.py init PLAN.json > STATE.json
python3 engine/mauforma.py next PLAN.json STATE.json
```

Paths here are illustrative; use absolute paths when working outside the Skill. Read the returned guides in order, at most three resources per batch. Mark only actually inspected IDs with `read PLAN.json STATE.json ID...` and save JSON output to a new file before replacing STATE.json; rerun next until required guides are read. Related links are optional lookup, not recursive preloading. For a completed work step, EVIDENCE.json has outputs keyed by the step's produces list, each a meaningful evidence location or concrete result. Run `complete PLAN.json STATE.json STEP EVIDENCE.json`; store output in a new file then replace state. A verification step additionally needs assessment (accepted/incomplete/failed) and checks keyed by obligations, with status PASS/FAIL/NOT_TESTED/BLOCKED/NOT_APPLICABLE and concrete evidence. A failure requires repair/rewind, or incomplete disclosure when actually blocked. Delivery status REPORTED or INCOMPLETE never means aesthetic VERIFIED. Use `rewind PLAN.json STATE.json STEP` to invalidate that step and downstream outputs, retaining actual inspected knowledge. On changed scope or capability choice, regenerate plan/state and revalidate previously performed work; do not copy completion records across plans blindly. The engine validates metadata and declared evidence shape, not evidence truth.

## 3. Knowledge maps and maintenance

`python3 engine/mauforma.py node ID` returns metadata and generated incoming links. `index` emits nodes, typed edges, backlinks and source digests; redirect to a task-local file if needed. `validate` validates graph coverage, target paths, relation types, prerequisite cycles and template contracts. Existing guides remain authoritative in their own scope. Existing legacy catalog and router remain compatibility inputs, guarded by parity validation; no automatic editorial equivalence or independent review is implied. No duplicate guide bodies. No bulk reading of all nodes. Use [knowledge maps](../maps/README.md) to explore domains. Treat repository checks and synthetic studies separately from actual product verification.
