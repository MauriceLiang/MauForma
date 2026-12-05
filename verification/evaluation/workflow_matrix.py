"""Exercise representative workflow plans and report their actual reading contracts."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine"))

from graph import compatible, compile_graph, read
from sections import excerpt_page
from workflow import advance, catalogs, initial_state, make_plan, mark_read, next_step, remaining_reading, rewind, step_resources


TASKS = {
    "product-creation": "Create an account workspace with real settings and navigation",
    "page-creation": "Create an accessible article index with a working filter",
    "product-redesign": "Redesign the monitoring workspace around recovery and active runs",
    "page-refinement": "Improve layout and information hierarchy on the comparison page",
    "component-engineering": "Unify the component used for the same selection action",
    "motion-engineering": "Review the state feedback, rapid interruption and reduced motion",
    "visual-engineering": "Refine foreground contrast and the component palette",
    "design-audit": "Inspect visible defects and record evidence for the current page",
    "localized-fix": "Restore an action clipped by the settings panel",
    "reference-fidelity": "Implement a bounded reference with approved tokens and assets",
}


def replay(plan, graph, reverse=False, resource_choices=None):
    """Run the declared contracts to report using explicit fixture evidence."""
    state = initial_state(plan)
    events = []
    while (item := next_step(plan, state, graph))["status"] == "ready":
        if reverse:
            item = next_step(plan, state, graph, item["ready_steps"][-1])
        step = item["step"]
        phase = step["id"]
        if set(item["inputs"]) != set(step["depends_on"]) or any(
                not value for value in item["inputs"].values()):
            raise ValueError(f"{phase} could not consume upstream fixture artifacts")
        deliveries = []
        while batch := item["resources"]["read_now"]:
            row = batch[0]
            key = row["id"]
            sections = [section["id"] for section in row.get("required_sections", [])]
            receipts = None
            if row.get("reviewed_sections"):
                text = remaining_reading(plan, state, graph, key, phase)
                receipts = [excerpt_page(text, max(4, len(text.encode("utf-8"))))["receipt"]]
            state = mark_read(plan, state, graph, [key], phase, sections,
                              sources=row["source_files"], receipts=receipts)
            deliveries.append({"guide": key, "kind": row["type"], **state["reading_log"][-1]})
            item = next_step(plan, state, graph, phase)
        evidence = {"outputs": {key: f"Contract replay fixture: {key}" for key in step["produces"]}}
        if phase == "resources":
            evidence["capability_resources"] = {key: {"mode": "original", "reason": "Contract replay fixture"}
                                               for key in plan["retrieval"]["selected"]}
            evidence["capability_resources"].update(resource_choices or {})
        if step["kind"] == "verification":
            evidence.update(assessment="incomplete", blocker="No product execution in contract replay",
                            checks={key: {"status": "NOT_TESTED", "evidence": "Contract replay fixture"}
                                    for key in step["obligations"]})
        if step["kind"] == "delivery":
            evidence["status"] = "INCOMPLETE"
        state = advance(plan, state, graph, phase, evidence)
        events.append({"step": phase, "inputs": list(item["inputs"]), "reads": deliveries, "fixture": evidence})
    after_rewind = rewind(plan, state, "verify")
    if {"verify", "report"} & after_rewind["completed"].keys() or "investigate" not in after_rewind["completed"]:
        raise ValueError("Rewind did not invalidate the dependent outputs")
    return events


def main():
    graph = compile_graph()
    templates, _, _ = catalogs()
    if set(templates) != set(TASKS):
        raise ValueError("Every workflow template needs a representative task")
    plans = []
    for template, query in TASKS.items():
        for framework, mode in (("react", "Operate"), ("vue", "Read"),
                                ("vanilla", "Experience"), ("vanilla", "Persuade")):
            plans.append({"template":template,"query":query,"framework":framework,"mode":mode})
    all_signals = ["navigation", "forms", "charts", "copy", "spacing"]
    all_modules = ["navigation-review", "form-review", "chart-review", "copy-review", "spacing-review"]
    for template, expected_suffix in (("page-refinement", "design"), ("design-audit", "audit")):
        plans.append({"template":template,"query":"Compare state and layout across the reporting workspace",
                      "framework":"react","mode":"Operate","signals":all_signals,"work_modules":all_modules,
                      "work_links":[{"before":"navigation-"+expected_suffix,"after":"form-"+expected_suffix}]})
    plans.append({"template":"page-refinement","query":"Review the scoped glass overlay and preserve shared subject identity",
                  "framework":"react","mode":"Operate","signals":["optics","continuity"],"permissions":["optics"],
                  "selected":["capability.optics","capability.continuity"]})
    plans.append({"template":"visual-engineering","query":"Plan a procedural scroll scene with expressive transitions",
                  "framework":"vanilla","mode":"Experience","signals":["scroll","creative","effects"],
                  "permissions":["creative-scene","expressive-motion"],"gpu":True,
                  "selected":["capability.scroll","capability.creative","capability.expressive-motion"]})
    rows, domain_hits, root_domains = [], Counter(), Counter()
    for task in plans:
        plan = make_plan(task, graph)
        state = initial_state(plan)
        rows_for_steps = []
        for step in plan["steps"]:
            root_domains.update(graph["nodes"][key]["domain"] for key in step["knowledge"])
            reading = step_resources(plan, state, graph, step)
            required = [*reading["read_now"], *reading["pending"]]
            domain_hits.update(graph["nodes"][row["id"]]["domain"] for row in required)
            if reading["blocked_required"]:
                raise ValueError(f"Incompatible mandatory resource in {task['template']}: {reading['blocked_required']}")
            rows_for_steps.append({
                "step": step["id"], "depends_on": step["depends_on"], "produces": step["produces"],
                "mandatory": {row["id"]: [s["id"] for s in row["required_sections"]]
                              if "required_sections" in row else "full" for row in required},
                "source_files": {row["id"]: row["source_files"] for row in required if row["source_files"]},
                "verification_tools": [row["id"] for row in reading.get("verification_tools", [])],
                "optional": [row["id"] for row in reading["optional_resources"]],
                "obligations": step["obligations"],
            })
        if plan["edit_authorized"] != any(s["step"] == "implement" for s in rows_for_steps):
            raise ValueError("Edit scope mismatch")
        verified = {key for step in rows_for_steps for key in step["obligations"]}
        if set(plan["mandatory_obligations"]) - verified:
            raise ValueError("Lost mandatory verification")
        rows.append({"task": plan["task"], "steps": rows_for_steps, "rule_sources": plan["retrieval"]["rule_details"],
                     "lifecycle": replay(plan, graph)})
    refused = []
    for task, expected in (
        ({**plans[-2], "permissions": []}, "authorized"),
        ({**plans[-2], "template": "design-audit"}, "Review cannot activate"),
        ({**plans[-3], "work_links": [{"before":"form-audit","after":"navigation-audit"},
                                     {"before":"navigation-audit","after":"form-audit"}]}, "Cyclic"),
    ):
        try:
            make_plan(task, graph)
        except ValueError as error:
            if expected.casefold() not in str(error).casefold():
                raise
            refused.append({"task": task, "reason": str(error)})
        else:
            raise ValueError("Unsafe matrix case unexpectedly accepted")
    reversed_branches = replay(make_plan(plans[-4], graph), graph, reverse=True)
    glisse = "implementation.glisse.segmented-control"
    source_replay = replay(make_plan(plans[-2], graph), graph, resource_choices={
        "capability.optics": {"mode": "adapt", "ids": [glisse], "reason": "Contract replay fixture"},
    })
    source_read = next(row for event in source_replay for row in event["reads"] if row["guide"] == glisse)
    if source_read["source_bytes"] <= 0:
        raise ValueError("An adopted implementation must load its accompanying sources")
    framework_matrix = []
    component = graph["nodes"][glisse]
    for framework in read(ROOT / "core/architecture.json")["frameworks"]:
        task = {"template": "component-engineering", "query": TASKS["component-engineering"],
                "framework": framework, "mode": "Operate"}
        plan = make_plan(task, graph)
        enabled = compatible(component, {**plan["task"], "permissions": ["optics"]})
        if compatible(component, plan["task"]) or enabled != (framework in component["frameworks"]):
            raise ValueError(f"Optical component compatibility changed for {framework}")
        framework_matrix.append({"framework": framework, "plan_id": plan["plan_id"],
                                 "glisse_with_optics": enabled, "glisse_without_optics": False})
    print(json.dumps({"scope":"CONTRACT REPLAY with fixture artifacts", "revision":graph["revision"],
                      "valid_cases":len(rows), "refused_cases":len(refused),
                      "planning_roots_by_domain":dict(sorted(root_domains.items())),
                      "required_items_by_domain":dict(sorted(domain_hits.items())),
                      "framework_compatibility":framework_matrix, "selected_source_replay":source_replay,
                      "plans":rows,"refusals":refused,"alternate_ready_order":reversed_branches}, indent=2,ensure_ascii=False))


if __name__ == "__main__":
    main()
