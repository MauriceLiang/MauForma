"""Exercise representative workflow plans and report their actual reading contracts."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine"))

from graph import compile_graph
from workflow import catalogs, initial_state, make_plan, step_resources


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


def main():
    graph = compile_graph()
    templates, _, _ = catalogs()
    if set(templates) != set(TASKS):
        raise ValueError("Every workflow template needs a representative task")
    plans = []
    for template, query in TASKS.items():
        for framework, mode in (("react","Operate"),("vue","Read"),("vanilla","Experience")):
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
                "optional": [row["id"] for row in reading["optional_resources"]],
                "obligations": step["obligations"],
            })
        if plan["edit_authorized"] != any(s["step"] == "implement" for s in rows_for_steps):
            raise ValueError("Edit scope mismatch")
        verified = {key for step in rows_for_steps for key in step["obligations"]}
        if set(plan["mandatory_obligations"]) - verified:
            raise ValueError("Lost mandatory verification")
        rows.append({"task": plan["task"], "steps": rows_for_steps})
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
    print(json.dumps({"scope":"planning and pre-read contracts", "revision":graph["revision"],
                      "valid_cases":len(rows), "refused_cases":len(refused),
                      "planning_roots_by_domain":dict(sorted(root_domains.items())),
                      "required_items_by_domain":dict(sorted(domain_hits.items())),
                      "plans":rows,"refusals":refused}, indent=2,ensure_ascii=False))


if __name__ == "__main__":
    main()
