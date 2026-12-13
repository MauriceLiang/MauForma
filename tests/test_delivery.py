"""Delivery contracts only. These cases do not measure design quality or provider usage."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
from delivery import execution_view, open_task, save_state
from graph import compile_graph, read
from section_search import focus_sections
from workflow import advance, initial_state, make_plan, mark_read, record_progress, rewind


class DeliveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = compile_graph()
        cls.task = {"template": "page-creation", "query": "Reconcile disputed invoices", "mode": "Operate"}
        cls.plan = make_plan(cls.task, cls.graph)

    def test_resume_keeps_work_separate_from_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            view = open_task(self.plan, folder, self.graph, target=4)
            self.assertEqual(view["status"], "paused-reading")
            self.assertFalse(view["resources"]["read_now"])
            file = Path(view["state_file"])
            state = read(file)
            note = record_progress(self.plan, state, self.graph, "investigate", "Located owner", "Trace request")
            save_state(file, state, note)
            resumed = open_task(self.plan, folder, self.graph)
            self.assertTrue(resumed["resumed"])
            self.assertEqual(resumed["work_note"]["next"], "Trace request")
            self.assertEqual(resumed["status"], "paused-reading")
            self.assertEqual(read(file)["completed"], {})
            self.assertNotIn("in_progress", rewind(self.plan, note, "investigate"))
            with self.assertRaises(ValueError):
                open_task(make_plan({**self.task, "mode": "Read"}, self.graph), folder, self.graph)
            self.assertEqual(read(file), note)

    def test_interrupted_replace_and_stale_writer(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "state.json"
            file.write_text('{"original": true}', encoding="utf-8")
            original = read(file)
            with patch("delivery.os.replace", side_effect=OSError("interrupted")), self.assertRaises(OSError):
                save_state(file, original, {})
            self.assertEqual(list(Path(folder).iterdir()), [file])
            self.assertEqual(read(file), original)
            with self.assertRaises(ValueError):
                save_state(file, {}, {"stale": True})
            self.assertEqual(read(file), original)

    def test_chapter_budget_preserves_other_required_sections(self):
        state = initial_state(self.plan)
        first = execution_view(self.plan, state, self.graph)["resources"]["read_now"][0]
        state = mark_read(self.plan, state, self.graph, [first["id"]])
        small = execution_view(self.plan, state, self.graph, batch=4)["resources"]["read_now"][0]
        self.assertEqual(len(small["required_sections"]), 1)
        self.assertGreater(small["pending_sections"], 0)
        state = mark_read(self.plan, state, self.graph, [small["id"]], sections=small["required_sections"])
        more = execution_view(self.plan, state, self.graph)["resources"]["read_now"][0]
        self.assertEqual(small["id"], more["id"])
        self.assertNotIn(small["required_sections"][0], more["required_sections"])
        with self.assertRaisesRegex(ValueError, "Read required guides"):
            advance(self.plan, state, self.graph, "investigate",
                    {"outputs": {"context": "fixture", "baseline": "fixture"}})

    def test_guidance_changes_by_task_without_changing_authority(self):
        def composition(plan):
            return next(step["actions"] for step in plan["steps"] if step["id"] == "composition-design")
        reading = make_plan({**self.task, "mode": "Read"}, self.graph)
        self.assertNotEqual(composition(self.plan), composition(reading))
        self.assertEqual(reading["task"]["permissions"], [])
        self.assertEqual(reading["task"]["selected"], [])

    def test_discovery_preserves_both_issues_and_does_not_select(self):
        for query, expected in [
            ("Restore selection on browser back while keeping keyboard focus visible",
             {"guide.navigation-architecture", "guide.theme-design"}),
            ("下拉框展开后超出视口，同时返回列表时要保留筛选",
             {"guide.component-consistency-and-selection-gate", "guide.navigation-architecture"}),
        ]:
            result = focus_sections(self.graph, query, self.plan["task"])
            self.assertTrue(result["selection_required"])
            self.assertLessEqual(len(result["suggestions"]), 3)
            self.assertTrue(expected <= {item["id"] for item in result["suggestions"]})
            self.assertEqual(result["unrepresented"], [])
