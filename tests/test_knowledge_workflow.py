"""Knowledge-first architecture regression; not actual Agent compliance evidence."""
import copy
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"engine"))
from graph import compile_graph,retrieve,node_resources
from workflow import task_search,replan,normalize,make_plan,initial_state,next_step,mark_read,advance,rewind,validate_catalogs

class KnowledgeWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph=compile_graph()

    def plan(self,**changes):
        task={"template":"page-refinement","query":"Improve layout and liquid glass","signals":["layout"],"framework":"react","mode":"Operate"}
        task.update(changes)
        return make_plan(task,self.graph)

    def test_search_before_template_and_design_join(self):
        result=task_search({"intent":"refine","scope":"page","query":"layout","signals":["layout"]},self.graph)
        self.assertEqual(result["suggested_templates"],["page-refinement"])
        self.assertFalse(result["template_confirmed"])
        p=self.plan(signals=["layout","optics","continuity"],permissions=["optics"],selected=["capability.optics","capability.continuity"])
        steps={s["id"]:s for s in p["steps"]}
        self.assertEqual(set(steps["design"]["depends_on"]),{"composition-design","interaction-design","art-direction"})
        self.assertEqual(set(steps["resources"]["depends_on"]),{"optics-design","motion-design"})
        self.assertEqual(steps["optics-design"]["depends_on"],steps["motion-design"]["depends_on"])

    def test_composable_work_modules_and_ready_branch_selection(self):
        p=self.plan(signals=["navigation","forms"],work_modules=["navigation-review","form-review"])
        steps={s["id"]:s for s in p["steps"]}
        self.assertEqual(set(steps["resources"]["depends_on"]),{"navigation-design","form-design"})
        self.assertEqual(steps["navigation-design"]["depends_on"],steps["form-design"]["depends_on"])
        state=initial_state(p)
        while next_step(p,state,self.graph)["step"]["id"]!="form-design":
            step=next_step(p,state,self.graph)["step"]
            state=self.read_required(p,state)
            state=advance(p,state,self.graph,step["id"],self.evidence(step))
        self.assertIn("navigation-design",next_step(p,state,self.graph)["ready_steps"])
        while True:
            item=next_step(p,state,self.graph,"navigation-design")
            ids=[x["id"] for x in item["resources"]["read_now"]]
            if not ids:break
            state=mark_read(p,state,self.graph,ids,"navigation-design")
        state=advance(p,state,self.graph,"navigation-design",self.evidence(steps["navigation-design"]))
        self.assertEqual(next_step(p,state,self.graph)["step"]["id"],"form-design")
        with self.assertRaises(ValueError):next_step(p,state,self.graph,"resources")
        with self.assertRaises(ValueError):self.plan(work_modules=["form-review"])
        audit=self.plan(template="design-audit",signals=["forms"],work_modules=["form-review"])
        audit_steps={step["id"]:step for step in audit["steps"]}
        self.assertEqual(audit_steps["form-audit"]["kind"], "audit")
        self.assertEqual(audit_steps["verify"]["depends_on"], ["form-audit"])
        self.assertFalse({"form-design", "resources", "implement"} & audit_steps.keys())

    def test_audit_dependencies_and_replan(self):
        from itertools import combinations
        from workflow import composable_modules
        catalog = composable_modules()
        for size in range(1, len(catalog) + 1):
            for selected in combinations(catalog, size):
                p = self.plan(template="design-audit", signals=[catalog[k]["signal"] for k in selected],
                              work_modules=list(selected))
                steps = {s["id"]: s for s in p["steps"]}
                self.assertEqual(set(steps["verify"]["depends_on"]), {catalog[k]["audit_step"] for k in selected})
        p = self.plan(template="design-audit", signals=["forms","navigation"], work_modules=["form-review","navigation-review"])
        state = initial_state(p)
        for key in ("investigate","locate","form-audit","navigation-audit"):
            step = next_step(p,state,self.graph,key)["step"]
            while batch := next_step(p,state,self.graph,key)["resources"]["read_now"]:
                state = mark_read(p,state,self.graph,[r["id"] for r in batch],key)
            state = advance(p,state,self.graph,key,self.evidence(step))
        self.assertEqual(replan(p,state,p["task"],self.graph)["state"], state)
        linked = {**p["task"], "work_links":[{"before":"navigation-audit","after":"form-audit"}]}
        self.assertEqual(replan(p,state,linked,self.graph)["invalidated"], ["form-audit"])
        self.assertFalse(replan(p,state,{**linked,"permissions":["optics"]},self.graph)["state"]["completed"])

    def test_component_excerpt_credit_and_required_source(self):
        from workflow import validate_state
        p = self.plan(template="component-engineering", signals=["optics"], permissions=["optics"], selected=["capability.optics"])
        state = initial_state(p)
        guide, source = "guide.glisse-component-reference", "implementation.glisse.menu"
        while (step := next_step(p,state,self.graph)["step"])["id"] != "implement":
            state = self.read_required(p,state)
            evidence = self.evidence(step)
            if step["id"] == "resources":
                evidence["capability_resources"] = {"capability.optics":{"mode":"adapt","ids":[source],"reason":"menu placement"}}
            state = advance(p,state,self.graph,step["id"],evidence)
        read = []
        while batch := next_step(p,state,self.graph)["resources"]["read_now"]:
            row = batch[0]
            if row["id"] == guide:
                from sections import excerpt_page
                from workflow import receipt_context, remaining_reading
                section = row["required_sections"][0]["id"]
                with self.assertRaises(ValueError):
                    mark_read(p,state,self.graph,[guide],sections=["s-choice-and-navigation"])
                with self.assertRaisesRegex(ValueError, "Context-bound"):
                    mark_read(p, state, self.graph, [guide], sections=[section], require_bound=True)
                body = remaining_reading(p, state, self.graph, guide, "implement", section=section)
                receipt = excerpt_page(body, max(4, len(body.encode("utf-8"))))["receipt"]
                with self.assertRaisesRegex(ValueError, "Context-bound"):
                    mark_read(p, state, self.graph, [guide], sections=[section], receipts=[receipt], require_bound=True)
                receipt["context"] = receipt_context(p, "implement", guide, "s-choice-and-navigation")
                with self.assertRaisesRegex(ValueError, "different reading context"):
                    mark_read(p, state, self.graph, [guide], sections=[section], receipts=[receipt], require_bound=True)
                receipt["context"] = receipt_context(p, "implement", guide, section)
                state = mark_read(p, state, self.graph, [guide], sections=[section], receipts=[receipt], require_bound=True)
                self.assertTrue(state["page_reads"][-1]["context_bound"])
                read.append(section)
            else:
                if row["id"] == source:
                    with self.assertRaises(ValueError):advance(p,state,self.graph,"implement",self.evidence(step))
                    with self.assertRaisesRegex(ValueError, "accompanying source"):
                        mark_read(p,state,self.graph,[source])
                state = mark_read(p,state,self.graph,[row["id"]],sources=row["source_files"])
        self.assertEqual(set(read), {"s-adoption-and-state","s-menus-and-overlays","s-material-and-theme"})
        self.assertNotIn(guide,state["loaded"])
        self.assertIn(source,state["loaded"])
        self.assertTrue(validate_state(p,advance(p,state,self.graph,"implement",self.evidence(step)),self.graph))
        state["section_reads"][guide][read[0]] = "stale"
        with self.assertRaises(ValueError):validate_state(p,state,self.graph)
        self.assertEqual(p,make_plan(p["task"],self.graph))

    def test_budgeted_excerpt_reassembles_exact_unicode_and_detects_drift(self):
        from sections import excerpt_page
        body = "布局\nMéthode 🎛️ 123\n" * 3
        cursor = None
        result = []
        while True:
            page = excerpt_page(body, 8, cursor)
            self.assertEqual(page["text_bytes"], len(page["text"].encode()))
            self.assertLessEqual(page["text_bytes"], 8)
            result.append(page["text"])
            cursor = page["next_cursor"]
            if cursor is None:
                break
            with self.assertRaises(ValueError):
                excerpt_page(body + "changed", 8, cursor)
        self.assertEqual("".join(result), body)
        with self.assertRaises(ValueError):
            excerpt_page(body, 3)

    def test_receipts_require_complete_current_subtree_in_order(self):
        from sections import excerpt_page, verify_page_coverage
        body = "## 🎛️ 中文\ntext\n### Child\nRequired rule\n"
        receipts = []
        cursor = None
        while True:
            page = excerpt_page(body, 10, cursor)
            receipts.append(page["receipt"])
            cursor = page["next_cursor"]
            if cursor is None:
                break
        self.assertEqual(verify_page_coverage(body, receipts)["text_bytes"], len(body.encode()))
        for wrong in (receipts[:-1], receipts[::-1], [*receipts, receipts[-1]]):
            with self.assertRaises(ValueError):
                verify_page_coverage(body, wrong)
        with self.assertRaises(ValueError):
            verify_page_coverage(body + "changed", receipts)
        direct = excerpt_page(body.split("###")[0], 1200)["receipt"]
        with self.assertRaises(ValueError):
            verify_page_coverage(body, [direct])

    def test_bound_receipt_refuses_reuse_in_a_different_plan(self):
        from sections import excerpt_page
        from workflow import receipt_context, remaining_reading
        first = self.plan(query="Improve the sales page")
        second = self.plan(query="Improve the activity page")
        state = initial_state(second)
        item = next_step(second, state, self.graph)
        guide = item["resources"]["read_now"][0]["id"]
        phase = item["step"]["id"]
        body = remaining_reading(second, state, self.graph, guide)
        receipt = excerpt_page(body, len(body.encode("utf-8")))["receipt"]
        receipt["context"] = receipt_context(first, phase, guide)
        with self.assertRaisesRegex(ValueError, "different reading context"):
            mark_read(second, state, self.graph, [guide], receipts=[receipt])
        receipt["context"] = receipt_context(second, phase, guide)
        result = mark_read(second, state, self.graph, [guide], receipts=[receipt])
        self.assertTrue(result["page_reads"][0]["context_bound"])

    def test_independent_rule_retains_full_guide_during_section_scoping(self):
        from workflow import step_resources
        plan = self.plan()
        choice = next(s for s in plan["steps"] if s["id"] == "resources")
        resources = step_resources(plan, initial_state(plan), self.graph, choice)
        batch = {r["id"]: r for r in resources["read_now"] + resources["pending"]}
        self.assertIn("rule.components", choice["knowledge"])
        self.assertNotIn("required_sections", batch["guide.component-library-first-gate"])
        self.assertIn("required_sections", batch["guide.layout-archetype-selection"])

    def test_partial_planning_keeps_navigation_state_and_restores_full_strategy_for_a_confirmed_change(self):
        guide = "guide.navigation-architecture"
        def reading(plan):
            phase = next(step for step in plan["steps"] if step["id"] == "interaction-design")
            return phase["reading_sections"][guide]

        baseline = self.plan(signals=["layout"])
        confirmed = self.plan(signals=["layout", "navigation", "workspace"])
        preserve_state = "s-3-cross-screen-conservation-of-identity-and-state"
        compare_ia = "s-2-real-ia-choices-not-three-skins-of-one-component"
        self.assertIn(preserve_state, reading(baseline))
        self.assertNotIn(compare_ia, reading(baseline))
        self.assertIn(compare_ia, reading(confirmed))
        phase = next(step for step in confirmed["steps"] if step["id"] == "interaction-design")
        self.assertNotIn("guide.product-experience-integration", phase["reading_sections"])

    def test_design_step_excerpts_do_not_satisfy_whole_guide_later(self):
        from workflow import step_resources
        plan = self.plan()
        step = next(s for s in plan["steps"] if s["id"] == "composition-design")
        guide, ids = next(iter(step["reading_sections"].items()))
        locate = next(s for s in plan["steps"] if s["id"] == "locate")
        implement = next(s for s in plan["steps"] if s["id"] == "implement")
        self.assertEqual(set(implement["reading_sections"][guide]), set(ids))
        state = initial_state(plan)
        early = step_resources(plan, state, self.graph, locate)
        self.assertNotIn(guide, [r["id"] for r in early["read_now"] + early["pending"]])
        rows = step_resources(plan, state, self.graph, step)
        offered = next(r for r in rows["read_now"] + rows["pending"] if r["id"] == guide)
        self.assertEqual({s["id"] for s in offered["required_sections"]}, set(ids))
        state["section_reads"][guide] = {s["id"]: s["fingerprint"] for s in self.graph["sections"][guide] if s["id"] in ids}
        rows = step_resources(plan, state, self.graph, step)
        self.assertNotIn(guide, [r["id"] for r in rows["read_now"] + rows["pending"]])
        full = step_resources(plan, state, self.graph, {"id": "verify", "knowledge": [guide]})
        self.assertEqual(full["read_now"][0]["id"], guide)

    def test_scoped_reading_reuses_parent_coverage_for_a_required_child(self):
        from workflow import scoped_resources
        graph = self.graph
        guide = "guide.liquid-glass-optics"
        headings = graph["sections"][guide]
        parent = next(h for h in headings if h["title"].startswith("2. Implementation paths"))
        child = next(h for h in headings if parent["start"] < h["start"] <= parent["end"])
        task = {"permissions": ["optics"], "framework": "react", "mode": "Operate"}
        state = {"loaded": [], "section_reads": {}}
        both = scoped_resources(graph, task, [guide], state, {guide: [parent["id"], child["id"]]})
        self.assertEqual([s["id"] for s in both["read_now"][0]["required_sections"]], [parent["id"]])
        state["section_reads"] = {guide: {parent["id"]: parent["fingerprint"]}}
        child_only = scoped_resources(graph, task, [guide], state, {guide: [child["id"]]})
        self.assertEqual(child_only["read_now"], [])

    def test_verification_tools_preserve_obligations_without_reading_their_source(self):
        from workflow import step_resources
        plan = self.plan()
        verify = next(step for step in plan["steps"] if step["id"] == "verify")
        resources = step_resources(plan, initial_state(plan), self.graph, verify)
        tools = {row["id"] for row in resources["verification_tools"]}
        self.assertIn("resource.scripts.audit-page-design", tools)
        self.assertIn("resource.scripts.audit-page-design", verify["obligations"])
        self.assertTrue(tools.isdisjoint(row["id"] for row in resources["read_now"] + resources["pending"]))

    def test_explicit_specialist_links_and_cycles(self):
        task=dict(signals=["navigation","forms"],work_modules=["navigation-review","form-review"])
        p=self.plan(**task,work_links=[{"before":"navigation-design","after":"form-design"}])
        steps={s["id"]:s for s in p["steps"]}
        self.assertIn("navigation-design",steps["form-design"]["depends_on"])
        self.assertEqual(set(steps["resources"]["depends_on"]),{"navigation-design","form-design"})
        self.assertEqual(p,make_plan(p["task"],self.graph))
        with self.assertRaises(ValueError):
            self.plan(**task,work_links=[{"before":"navigation-design","after":"form-design"},{"before":"form-design","after":"navigation-design"}])
        with self.assertRaises(ValueError):
            self.plan(**task,work_links=[{"before":"verify","after":"form-design"}])

    def test_mandatory_checks_cannot_be_waived(self):
        from workflow import check_evidence
        p=self.plan()
        step=next(s for s in p["steps"] if s["id"]=="verify")
        self.assertTrue(p["mandatory_obligations"])
        e=self.evidence(step)
        e["checks"][p["mandatory_obligations"][0]]["status"]="NOT_APPLICABLE"
        with self.assertRaises(ValueError):check_evidence(step,e,p)

    def test_graph_and_workflow_revisions_and_extra_decisions(self):
        from workflow import check_evidence,workflow_revision
        p=self.plan()
        self.assertEqual(p["workflow_revision"],workflow_revision())
        step=next(s for s in p["steps"] if s["id"]=="resources")
        e=self.evidence(step)
        e["capability_resources"]={"capability.optics":{"mode":"original","reason":"unselected","ids":[]}}
        with self.assertRaises(ValueError):check_evidence(step,e,p)

    def test_section_search(self):
        from section_search import search_sections
        results=search_sections(self.graph,"reduced motion",{"permissions":[],"framework":"react","mode":"Operate"})
        self.assertTrue(results)
        self.assertTrue(all(row["selection_required"] and row["start"]<=row["matched_line"]<=row["end"] for row in results))

    def test_compound_section_search_keeps_both_issues_in_view(self):
        from section_search import search_sections
        hits = search_sections(self.graph, "设置页同一行的下拉框展开后超出视口，同时说明文字和标签也错位",
                               {"permissions": [], "framework": "vue", "mode": "Operate"}, limit=3)
        guides = {hit["id"] for hit in hits}
        self.assertEqual(len(guides), 3)
        self.assertIn("guide.settings-form-layout-gate", guides)
        self.assertIn("guide.component-consistency-and-selection-gate", guides)

    def test_concept_search_explains_cues_without_enabling_capabilities(self):
        from section_search import search_sections, suggest_intents
        query = "Keep keyboard focus visible but do not add optical effects."
        self.assertTrue(any("do not add" in clause for clause in suggest_intents(query)))
        task = {"permissions": [], "framework": "vue", "mode": "Operate"}
        hits = search_sections(self.graph, "后台异步失败需要一个可信的重试入口", task, explain=True)
        self.assertEqual(hits[0]["id"], "guide.task-center-run-monitor-design")
        self.assertIn("run-state", {c["id"] for c in hits[0]["ranking"]["concepts"]})
        plan = self.plan(query=query)
        self.assertNotIn("capability.optics", plan["retrieval"]["selected"])

    def test_budget_narrows_batch_without_discarding_reading(self):
        from workflow import apply_reading_limits, budget_reading, reading_totals
        plan = self.plan()
        state = initial_state(plan)
        step = next_step(plan, state, self.graph)
        resources = step["resources"]
        sized = budget_reading(resources, 4)
        self.assertTrue(sized["reading_budget"]["oversize_item"])
        self.assertEqual(len(sized["read_now"]), 1)
        self.assertEqual([r["id"] for r in sized["read_now"] + sized["pending"]],
                         [r["id"] for r in resources["read_now"] + resources["pending"]])
        with self.assertRaises(ValueError):
            advance(plan, state, self.graph, step["step"]["id"], self.evidence(step["step"]))
        recorded = mark_read(plan, state, self.graph, [sized["read_now"][0]["id"]])
        accounting = reading_totals(recorded, target=4)
        self.assertEqual(accounting["recorded_text_bytes"], sized["read_now"][0]["text_bytes"])
        self.assertEqual(accounting["model_tokens"], "UNAVAILABLE")
        self.assertTrue(accounting["target_exceeded"])
        task_sized = apply_reading_limits(step, state, target=4)
        self.assertEqual(task_sized["task_reading"]["next_batch_status"], "MANDATORY_OVER_BUDGET")
        self.assertGreater(task_sized["task_reading"]["minimum_target_increase_bytes"], 0)
        self.assertEqual(task_sized["resources"]["read_now"][0]["id"], sized["read_now"][0]["id"])

    def test_remaining_reading_preserves_unread_text_around_subtree(self):
        from sections import address_sections, unread_text
        lines = ["Intro", "# Guide", "Context", "## Known", "Previously read", "### Child", "Read with parent",
                 "## Unread", "Still required"]
        headings = [{"level": level, "title": title, "start": start}
                    for level, title, start in [(1,"Guide",2),(2,"Known",4),(3,"Child",6),(2,"Unread",8)]]
        address_sections(headings, lines)
        self.assertEqual(unread_text("\n".join(lines), headings[1:3]), "Intro\n# Guide\nContext\n## Unread\nStill required")

    def test_section_alias_resolves_data_contract_and_plot_guidance(self):
        from section_search import search_sections
        task = {"permissions": [], "framework": "react", "mode": "Operate"}
        rows = search_sections(self.graph, "The chart axes align but missing values look like zeros", task, limit=3)
        chapters = {row["id"]: row["section"] for row in rows}
        self.assertEqual(chapters["guide.comparison-page-design"], "s-gate-c2-data-contract-truth-outranks-three-colored-lines")
        self.assertEqual(chapters["guide.chart-interior-alignment"], "s-alignment-does-not-mean-forcing-every-canvas-to-the-same-height")

    def test_compound_retrieval_and_compatibility_reasons(self):
        from graph import find_resources,lookup_knowledge
        task={"framework":"react","mode":"Operate","permissions":["optics"]}
        rows=find_resources(self.graph,"优化分段选择器拖动效果",task)
        self.assertEqual(rows[0]["id"],"implementation.glisse.segmented-control")
        rows=find_resources(self.graph,"Glisse segmented control",task)
        self.assertTrue(any(x["id"]=="implementation.glisse.segmented-control" for x in rows[:3]))
        blocked=find_resources(self.graph,"分段选择器",{**task,"framework":"vue"})
        self.assertIn("framework",blocked[0]["blocked_reasons"])
        self.assertTrue(lookup_knowledge(self.graph,"reduced motion",task))

    def test_scope_and_final_verification(self):
        result=task_search({"intent":"refine","scope":"product","query":"layout","signals":["layout"]},self.graph)
        self.assertEqual(result["suggested_templates"],["product-redesign"])
        p=self.plan()
        self.assertIn("rule.components",p["retrieval"]["active_rules"])
        steps={s["id"]:s for s in p["steps"]}
        self.assertEqual(steps["verify"]["obligations"],steps["refine"]["obligations"])
        self.assertTrue(steps["refine"]["obligations"])

    def test_rewind_keeps_independent_design_branches(self):
        p=self.plan()
        state=initial_state(p)
        for s in p["steps"]:
            if s["id"]=="resources":break
            state=self.read_required(p,state)
            state=advance(p,state,self.graph,s["id"],self.evidence(s))
        state=rewind(p,state,"composition-design")
        self.assertIn("interaction-design",state["completed"])
        self.assertIn("art-direction",state["completed"])
        self.assertNotIn("design",state["completed"])
        self.assertEqual(next_step(p,state,self.graph)["step"]["id"],"composition-design")

    def test_generated_sections_and_compatibility(self):
        self.assertGreater(len(self.graph["sections"]["guide.visual-qa"]),20)
        self.assertTrue(self.graph["document_links"])
        self.assertEqual(self.graph["legacy_projection"],__import__("json").loads((ROOT/"resources/data/reference-routing.json").read_text("utf-8")))
        from graph import find_resources
        results=find_resources(self.graph,"分段选择器",{"framework":"react","permissions":["optics"],"mode":"Operate"})
        self.assertEqual(results[0]["id"],"implementation.glisse.segmented-control")
        self.assertTrue(results[0]["compatible"])
        self.assertIn("resources/vendor/glisse/src/internal/segments.tsx",results[0]["source_files"])
        denied=find_resources(self.graph,"分段选择器",{"framework":"vue","permissions":["optics"],"mode":"Operate"})
        self.assertFalse(denied[0]["compatible"])

    def test_heading_insertions_and_review_drift(self):
        from sections import address_sections, section_text
        from editorial import governance
        def address(lines):
            headings = [{"title": line.lstrip("# "), "level": len(line) - len(line.lstrip("#")), "start": i}
                        for i, line in enumerate(lines, 1) if line.startswith("#")]
            address_sections(headings, lines)
            return {h["title"]: h for h in headings}
        old = address(["# Intro", "## Menu", "prefix", "### Focus", "return"])
        lines = ["# Intro", "## Sheet", "## Menu", "prefix", "### Focus", "return"]
        new = address(lines)
        self.assertEqual(old["Menu"]["id"], new["Menu"]["id"])
        self.assertEqual(old["Menu"]["fingerprint"], new["Menu"]["fingerprint"])
        self.assertNotEqual(old["Menu"]["legacy_id"], new["Menu"]["legacy_id"])
        self.assertEqual(section_text(lines, new["Menu"], direct=True), "## Menu\nprefix\n")
        g = copy.deepcopy(self.graph)
        record = governance(g)
        self.assertEqual(set(record["guide_review"]), set(g["sections"]))
        source = record["decisions"][0]["sources"][0]
        section = next(s for s in g["sections"][source["guide"]] if s["id"] == source["section"])
        section["fingerprint"] = "changed"
        self.assertEqual(governance(g)["guide_review"][source["guide"]]["status"], "needs-recheck")

    def test_strict_editorial_audit_writes_report_when_a_review_is_stale(self):
        import io
        import json
        from contextlib import redirect_stderr, redirect_stdout
        from unittest.mock import patch
        from editorial import governance
        from mauforma import main

        graph = copy.deepcopy(self.graph)
        rows = governance(graph)["guide_review"]
        guide = next(key for key, row in rows.items() if row["status"] == "full-reviewed")
        deferred = next(key for key, row in rows.items()
                        if key != guide and not row["families"] and not row["decisions"])
        ledger = json.loads((ROOT / "knowledge/editorial/families.json").read_text(encoding="utf-8"))
        ledger["full_reviews"] = [record for record in ledger["full_reviews"] if record["guide"] != deferred]

        def run_audit(flag, expected):
            stdout, stderr = io.StringIO(), io.StringIO()
            with (patch("mauforma.compile_graph", return_value=graph),
                  patch("editorial.read", return_value=ledger),
                  patch.object(sys, "argv", ["mauforma.py", "audit-knowledge", flag]),
                  redirect_stdout(stdout), redirect_stderr(stderr)):
                self.assertEqual(main(), expected)
            return json.loads(stdout.getvalue())["governance"]["guide_review"], stderr.getvalue()

        for expected in (0, 1):
            if expected:
                graph["resource_digests"][rows[guide]["path"]] = "changed"
            reported, error = run_audit("--fail-on-stale-review", expected)
            self.assertEqual(reported[deferred]["status"], "pending")
            self.assertEqual(reported[guide]["status"], "needs-recheck" if expected else "full-reviewed")
            self.assertEqual(guide in error, bool(expected))
        reported, error = run_audit("--require-full-review", 1)
        self.assertIn("Current whole-guide review required", error)
        self.assertEqual(reported[deferred]["status"], "pending")

    def test_studies_and_implementations_are_optional(self):
        p=self.plan(signals=["optics"],permissions=["optics"],selected=["capability.optics"])
        result=node_resources(self.graph,p["task"],["capability.optics"],budget=100)
        self.assertIn("implementation.glisse",[x["id"] for x in result["optional_resources"]])
        self.assertNotIn("implementation.glisse",[x["id"] for x in result["read_now"]])
        craft=node_resources(self.graph,p["task"],["topic.craft"],budget=100)
        self.assertIn("study.usage",[x["id"] for x in craft["optional_resources"]])
        self.assertFalse(any(x["type"]=="study" for x in craft["read_now"]))

    def test_generated_index_bundle_and_audit(self):
        from indexing import bundle,audit,render_map
        import tempfile,json
        with tempfile.TemporaryDirectory() as d:
            manifest=bundle(self.graph,Path(d))
            self.assertEqual(manifest["counts"]["nodes"],len(self.graph["nodes"]))
            self.assertEqual(json.loads((Path(d)/"backlinks.json").read_text("utf-8")),self.graph["backlinks"])
            self.assertIn("guide_count",audit(self.graph))
            self.assertIn("implementation.glisse.segmented-control",render_map(self.graph,"materials"))

    def test_all_domain_maps_and_no_isolated_nodes(self):
        from indexing import render_map,audit
        for domain in {n["domain"] for n in self.graph["nodes"].values()}:
            self.assertEqual((ROOT/"maps"/(domain+".md")).read_text("utf-8"),render_map(self.graph,domain))
        self.assertEqual(audit(self.graph)["isolated_nodes"],[])

    def test_candidate_decision_required_before_resources(self):
        p=self.plan(signals=["layout","optics"],permissions=["optics"])
        self.assertEqual(p["retrieval"]["unresolved_capabilities"],["capability.optics"])
        state=initial_state(p)
        for step in p["steps"]:
            state=self.read_required(p,state)
            if step["id"]=="resources":
                with self.assertRaises(ValueError):advance(p,state,self.graph,step["id"],self.evidence(step))
                break
            state=advance(p,state,self.graph,step["id"],self.evidence(step))
        p=self.plan(signals=["layout","optics"],permissions=["optics"],declined=["capability.optics"])
        self.assertEqual(p["retrieval"]["unresolved_capabilities"],[])
        self.assertNotIn("rule.optics",p["retrieval"]["active_rules"])

    def test_complete_migration_and_backlinks(self):
        self.assertTrue(validate_catalogs(self.graph))
        nodes=self.graph["nodes"]
        self.assertEqual(sum(n["type"]=="guide" for n in nodes.values()),len(list((ROOT/"knowledge/guides").rglob("*.md"))))
        self.assertEqual(sum(n["type"]=="topic" for n in nodes.values()),30)
        self.assertIn("implementation.glisse",nodes)
        self.assertTrue(any(e["source"]=="capability.optics" for e in self.graph["backlinks"]["implementation.glisse"]))
        self.assertEqual(self.graph["revision"],compile_graph()["revision"])

    def test_hint_not_permission_or_selection(self):
        p=self.plan()
        self.assertTrue(any(x["id"]=="topic.optics" for x in p["retrieval"]["hints"]))
        self.assertNotIn("capability.optics",p["retrieval"]["candidates"])
        self.assertNotIn("rule.optics",p["retrieval"]["active_rules"])
        self.assertNotIn("optics-design",[s["id"] for s in p["steps"]])

    def test_authorized_candidate_is_not_active(self):
        p=self.plan(signals=["layout","optics"],permissions=["optics"])
        self.assertIn("capability.optics",p["retrieval"]["candidates"])
        self.assertNotIn("rule.optics",p["retrieval"]["active_rules"])
        self.assertNotIn("verification.optical-product",p["retrieval"]["verification"])
        self.assertNotIn("optics-design",[s["id"] for s in p["steps"]])

    def test_selected_capability_inserts_and_verifies(self):
        p=self.plan(signals=["layout","optics","continuity"],permissions=["optics"],selected=["capability.optics","capability.continuity"])
        ids=[s["id"] for s in p["steps"]]
        self.assertLess(ids.index("optics-design"),ids.index("resources"))
        self.assertLess(ids.index("motion-design"),ids.index("resources"))
        self.assertIn("rule.optics",p["retrieval"]["active_rules"])
        self.assertIn("verification.optical-product",p["retrieval"]["verification"])
        self.assertIn("resource.scripts.validate-glisse-vendor",p["retrieval"]["repository_checks"])
        self.assertNotIn("resource.scripts.validate-glisse-vendor",p["retrieval"]["verification"])
        self.assertEqual(p,make_plan(p["task"],self.graph))

    def test_permission_and_stack_boundaries(self):
        with self.assertRaises(ValueError):
            self.plan(signals=["optics"],selected=["capability.optics"])
        p=self.plan(signals=["optics"],permissions=["optics"],selected=["capability.optics"],framework="vue")
        result=node_resources(self.graph,p["task"],["capability.optics"],budget=100)
        ids=[x["id"] for x in result["optional_resources"]]
        self.assertNotIn("implementation.glisse",ids)
        self.assertIn("implementation.glisse-optics",ids)

    def test_review_and_narrow_scope(self):
        p=self.plan(template="design-audit",signals=["optics"],permissions=["optics"],observed=["capability.optics"])
        self.assertFalse(p["edit_authorized"])
        self.assertIn("rule.optics",p["retrieval"]["active_rules"])
        self.assertNotIn("implement",[s["id"] for s in p["steps"]])
        self.assertNotIn("optics-design",[s["id"] for s in p["steps"]])
        with self.assertRaises(ValueError):
            self.plan(template="design-audit",signals=["optics"],permissions=["optics"],selected=["capability.optics"])
        p=self.plan(template="localized-fix",signals=["spacing"],excluded=["edge","copy","overlap"])
        self.assertNotIn("design",[s["id"] for s in p["steps"]])
        self.assertTrue({"rule.edge","rule.copy","rule.overlap"}<=set(p["retrieval"]["active_rules"]))

    def read_required(self,p,state):
        while True:
            n=next_step(p,state,self.graph)
            ids=[x["id"] for x in n["resources"]["read_now"]]
            if not ids:return state
            self.assertLessEqual(len(ids),3)
            sources = [path for row in n["resources"]["read_now"] for path in row["source_files"]]
            state=mark_read(p,state,self.graph,ids,sources=sources)

    def evidence(self,step,assessment="accepted"):
        e={"outputs":{k:"concrete test fixture evidence" for k in step["produces"]}}
        if step["kind"]=="verification":
            e.update(assessment=assessment,blocker="fixture blocker" if assessment=="incomplete" else "",checks={k:{"status":"PASS" if assessment=="accepted" else "BLOCKED","evidence":"fixture review"} for k in step["obligations"]})
        if step["kind"]=="delivery":e["status"]="REPORTED"
        return e

    def test_required_order_reads_and_rewind(self):
        p=self.plan(template="localized-fix",signals=["spacing"])
        state=initial_state(p)
        first=p["steps"][0]
        with self.assertRaises(ValueError):advance(p,state,self.graph,"implement",{})
        with self.assertRaises(ValueError):advance(p,state,self.graph,first["id"],self.evidence(first))
        with self.assertRaises(ValueError):mark_read(p,state,self.graph,["implementation.glisse"])
        for s in p["steps"][:3]:
            state=self.read_required(p,state)
            state=advance(p,state,self.graph,s["id"],self.evidence(s))
        step=next_step(p,state,self.graph)["step"]
        self.assertEqual(step["id"],"verify")
        state=self.read_required(p,state)
        with self.assertRaises(ValueError):
            advance(p,state,self.graph,"verify",self.evidence(step,"failed"))
        state=rewind(p,state,"locate")
        self.assertEqual(list(state["completed"]),["investigate"])
        self.assertEqual(next_step(p,state,self.graph)["step"]["id"],"locate")

    def test_incomplete_delivery_not_verified(self):
        p=self.plan(template="localized-fix",signals=["spacing"])
        state=initial_state(p)
        for s in p["steps"][:-1]:
            state=self.read_required(p,state)
            state=advance(p,state,self.graph,s["id"],self.evidence(s,"incomplete" if s["id"]=="verify" else "accepted"))
        state=self.read_required(p,state)
        item=next_step(p,state,self.graph)
        self.assertEqual(item["delivery_status"],"INCOMPLETE")
        e=self.evidence(item["step"])
        with self.assertRaises(ValueError):advance(p,state,self.graph,"report",e)
        e["status"]="INCOMPLETE"
        state=advance(p,state,self.graph,"report",e)
        self.assertFalse(next_step(p,state,self.graph)["automatic_verification"])
