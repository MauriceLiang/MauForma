#!/usr/bin/env python3
"""Validate original MauForma style knowledge, provenance and required task routes."""
from __future__ import annotations
from graph_discovery import discoverable
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NEEDED = [
    "resources/data/style-knowledge.json", "knowledge/guides/design-style-catalog.md",
    "knowledge/guides/task-center-run-monitor-design.md", "knowledge/guides/run-monitor-case.md",
    "resources/data/task-center-reference-cases.json", "resources/schemas/task-center-run.schema.json",
    "laboratory/diagnostics/task-center-layout-lab.html", "laboratory/examples/task-center-demo.json",
    "verification/tools/validate_task_center.py", "tests/test_task_center.py",
    "tests/task_center_browser_smoke.mjs",
    "knowledge/guides/comparison-page-design.md", "knowledge/guides/chart-interior-alignment.md",
    "knowledge/guides/comparison-ux-case.md", "resources/data/comparison-reference-cases.json",
    "resources/schemas/comparison-contract.schema.json", "laboratory/diagnostics/comparison-layout-lab.html",
    "laboratory/examples/comparison-contract-demo.json", "verification/tools/validate_comparison_contract.py",
    "verification/tools/audit_comparison_ui.mjs", "tests/test_comparison_contract.py",
    "knowledge/guides/grid-alignment-and-viewport-safety.md",
    "knowledge/guides/grid-alignment-case.md",
    "resources/data/layout-integrity-patterns.json", "resources/schemas/layout-integrity.schema.json",
    "laboratory/examples/layout-integrity-demo.json", "laboratory/diagnostics/grid-and-viewport-lab.html",
    "verification/tools/validate_layout_integrity.py", "verification/tools/audit_rendered_layout.mjs",
    "tests/test_layout_integrity.py",
    "knowledge/guides/page-density-and-content-priority.md", "knowledge/guides/whitespace-and-surface-composition.md",
    "knowledge/guides/overview-density-case.md", "resources/data/page-density-profiles.json",
    "resources/schemas/page-content-plan.schema.json", "laboratory/diagnostics/page-density-lab.html",
    "laboratory/examples/page-content-plan-demo.json", "verification/tools/validate_page_content_plan.py",
    "tests/test_page_content_plan.py",
    "knowledge/guides/navigation-architecture.md", "resources/data/navigation-pattern-catalog.json",
    "resources/schemas/navigation-decision.schema.json", "laboratory/diagnostics/navigation-layout-lab.html",
    "laboratory/examples/navigation-decision.pending.json",
    "verification/tools/validate_navigation_architecture.py", "tests/test_navigation_architecture.py",
    "knowledge/guides/sidebar-color-discovery.md", "knowledge/guides/sidebar-color-reference-cases.md",
    "laboratory/examples/sidebar-color-discovery-dialogues.md", "resources/data/sidebar-color-directions.json",
    "laboratory/diagnostics/sidebar-color-preview.html", "resources/schemas/sidebar-color-decision.schema.json",
    "laboratory/examples/sidebar-color-decision.pending.json",
    "verification/tools/validate_sidebar_color_decision.py", "tests/test_sidebar_color_choice.py",
    "knowledge/guides/semantic-copy-hygiene.md", "knowledge/guides/typography-hierarchy.md",
    "resources/data/typography-role-guidelines.json", "laboratory/diagnostics/typography-reading-lab.html",
    "verification/tools/audit_readability.py", "tests/test_content_typography.py",
    "resources/schemas/composition-brief.schema.json", "laboratory/examples/composition/repo-analysis.json",
    "laboratory/diagnostics/composition-layout-lab.html", "knowledge/guides/composition-first-design.md",
    "knowledge/guides/palette-art-direction.md", "knowledge/guides/visual-critique-loop.md",
    "verification/tools/validate_composition_brief.py", "tests/test_composition_brief.py",
    "knowledge/guides/aesthetic-authorship.md", "knowledge/guides/art-direction-critique.md",
    "knowledge/guides/design-dna-protocol.md", "knowledge/guides/project-design-hierarchy.md",
    "knowledge/guides/react-component-engineering.md", "knowledge/guides/vue-component-engineering.md",
    "knowledge/guides/browser-qa-protocol.md", "verification/tools/search_design_knowledge.py",
    "verification/tools/audit_frontend.py", "tests/test_design_intelligence.py",
    "verification/tools/init_design_system.py", "tests/test_design_system_manager.py",
    "verification/tools/browser_qa.mjs",
    "verification/tools/search_design_cases.py", "knowledge/guides/external-design-case-library.md",
    "resources/data/external-design-cases.json", "tests/test_external_design_cases.py",
    "knowledge/guides/sidebar-navigation-design.md", "knowledge/guides/workspace-component-refinement.md",
    "resources/data/sidebar-palette-examples.json", "laboratory/diagnostics/sidebar-refinement-gallery.html",
    "verification/tools/validate_ui_patterns.py", "tests/test_ui_patterns.py",
    "resources/data/visual-tech-catalog.json", "knowledge/guides/visual-tech-selection-12.md",
    "verification/tools/search_visual_tech.py", "tests/test_visual_tech_selection.py",
]
REQUIRED_FIELDS = {
    "id", "name", "modes", "sites", "keywords", "first_impression",
    "layout", "typography", "palette", "motion", "dials", "assets",
    "why", "tradeoffs", "good_case", "bad_case", "source_urls", "origin",
}


def validate() -> list[str]:
    errors = [f"Missing {p}" for p in NEEDED if not (ROOT / p).is_file()]
    try:
        data = json.loads((ROOT / "resources/data/style-knowledge.json").read_text("utf-8"))
        styles = data["styles"]
        if len(styles) != 8:
            errors.append(f"Expected 8 independent styles, got {len(styles)}")
        ids = [s["id"] for s in styles]
        if len(ids) != len(set(ids)):
            errors.append("Duplicate style ID")
        for s in styles:
            missing = REQUIRED_FIELDS - s.keys()
            if missing:
                errors.append(f"{s.get('id','?')} missing {sorted(missing)}")
                continue
            if not s["why"] or not s["good_case"] or not s["bad_case"] or not s["source_urls"]:
                errors.append(f"Missing why/examples/provenance for {s['id']}")
            for dial, bounds in s["dials"].items():
                if dial not in ("variance", "motion", "density") or len(bounds) != 2 or not 0 <= bounds[0] <= bounds[1] <= 10:
                    errors.append(f"Invalid {dial} for {s['id']}")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"Invalid knowledge data: {exc}")
    try:
        external = json.loads((ROOT / "resources/data/external-design-cases.json").read_text("utf-8"))
        examples = external["cases"]
        if len(examples) != 84:
            errors.append(f"External source index expected 84 records, got {len(examples)}")
        if len({x["id"] for x in examples}) != len(examples):
            errors.append("Duplicate external design case id")
        for case in examples:
            if case["review_status"] not in ("sampled", "candidate", "indexed_unreviewed"):
                errors.append("Bad external review status: " + case["id"])
            if not case["source_url"].startswith(
                "https://github.com/VoltAgent/awesome-design-md/blob/" + external["source_snapshot_sha"] + "/design-md/"
            ):
                errors.append("Unpinned or unexpected source: " + case["id"])
            if case["source_type"] != "third_party_design_analysis_not_brand_official":
                errors.append("Official-brand confusion: " + case["id"])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"External case index error: {exc}")
    try:
        visual = json.loads((ROOT / "resources/data/visual-tech-catalog.json").read_text("utf-8"))
        tools = visual["tools"]
        if len(tools) != 12 or len({t["id"] for t in tools}) != 12:
            errors.append("Expected 12 distinct visual technologies")
        required = {"id", "name", "kind", "keywords", "goal", "best_for", "avoid", "combines_with",
                    "lightweight_alternative", "frameworks", "perf", "api", "coverage"}
        for tool in tools:
            if not required.issubset(tool):
                errors.append("Incomplete visual technology: " + str(tool.get("id")))
            if not tool["api"].startswith("https://"):
                errors.append("Missing official HTTPS source: " + tool["id"])
        ids = {t["id"] for t in tools} | {"native-css", "native-svg"}
        if len(visual["scenarios"]) != 9:
            errors.append("Expected 9 scenario combinations")
        for combo in visual["scenarios"]:
            if not set(combo["recommended"] + combo["optional"]).issubset(ids):
                errors.append("Unknown technology in scenario " + combo["id"])
        native = next((t for t in tools if t["id"] == "svg-filter"), {})
        if native.get("kind") != "browser-native":
            errors.append("SVG Filter must remain a native browser technique")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"Visual technology catalog error: {exc}")
    try:
        from validate_ui_patterns import validate as validate_ui
        errors.extend(validate_ui())
    except (ImportError, OSError, ValueError) as exc:
        errors.append(f"UI-pattern validation unavailable: {exc}")
    try:
        from validate_composition_brief import validate_repository as validate_composition
        errors.extend(validate_composition())
    except (ImportError, OSError, ValueError) as exc:
        errors.append(f"Composition validation unavailable: {exc}")
    try:
        from audit_readability import validate_catalog as validate_typography
        errors.extend(validate_typography())
    except (ImportError, OSError, ValueError) as exc:
        errors.append(f"Typography validation unavailable: {exc}")
    try:
        from validate_sidebar_color_decision import validate_repository as validate_sidebar_colors
        errors.extend(validate_sidebar_colors())
    except (ImportError, OSError, ValueError) as exc:
        errors.append(f"Sidebar user color choice validation unavailable: {exc}")
    try:
        from validate_navigation_architecture import validate_repository as validate_navigation
        errors.extend(validate_navigation())
    except (ImportError, OSError, ValueError) as exc:
        errors.append(f"Navigation architecture validation unavailable: {exc}")
    try:
        from validate_page_content_plan import validate_repository as validate_page_content
        errors.extend(validate_page_content())
    except (ImportError, OSError, ValueError) as exc:
        errors.append(f"Page content priority validation unavailable: {exc}")
    try:
        from validate_layout_integrity import validate_repository as validate_alignment
        errors.extend(validate_alignment())
    except (ImportError, OSError, ValueError) as exc:
        errors.append(f"Grid and scroll-end safety validation unavailable: {exc}")
    try:
        from validate_comparison_contract import validate_repository as validate_comparison
        errors.extend(validate_comparison())
    except (ImportError, OSError, ValueError) as exc:
        errors.append(f"Comparison data and plot integrity validation unavailable: {exc}")
    try:
        from validate_task_center import validate_repository as validate_run_monitor
        errors.extend(validate_run_monitor())
    except (ImportError, OSError, ValueError) as exc:
        errors.append(f"Task center run monitoring validation unavailable: {exc}")
    skill = (ROOT / "SKILL.md").read_text("utf-8")
    for needed in ("search_design_knowledge.py", "art-direction-critique.md", "browser-qa-protocol.md", "project-design-hierarchy.md", "search_design_cases.py", "external-design-case-library.md", "search_visual_tech.py", "visual-tech-selection-12.md"):
        if not discoverable(needed, ROOT):
            errors.append(f"SKILL.md missing task route: {needed}")
    return errors


if __name__ == "__main__":
    errors = validate()
    for issue in errors:
        print("ERROR:", issue)
    print("MauForma design intelligence:", "PASS" if not errors else "FAIL")
    raise SystemExit(bool(errors))
