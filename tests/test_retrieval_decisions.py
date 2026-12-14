"""Independent semantic choices steer reading, without granting permissions."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import graph
from section_search import ConceptIndex, build_section_index, decision_catalog, focus_sections


class DecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = graph.compile_graph()
        cls.index = build_section_index(cls.graph)

    def test_joint_cues_require_local_independent_evidence(self):
        index = ConceptIndex({"retrieval_concepts": {"pair": {
            "cues": [["wide", "canvas"]], "facets": [["a", "b"]]}}})
        self.assertFalse(list(index.find("wide. new canvas", {})))
        self.assertTrue(list(index.find("wide canvas", {})))
        self.assertFalse(list(index.find("panel", {"a": {"panel"}, "b": {"panel"}})))
        self.assertFalse(list(index.find("panel。input", {"a": {"panel"}, "b": {"input"}})))
        self.assertTrue(list(index.find("panel input", {"a": {"panel"}, "b": {"input"}})))

    def test_every_decision_can_reach_its_actual_chapter(self):
        task = {"permissions": [], "mode": "Operate", "framework": "react"}
        for name in decision_catalog(self.graph):
            with self.subTest(name=name):
                key = self.graph["retrieval_concepts"][name]["guides"][0]
                out = focus_sections(self.graph, "unfamiliar phrasing", task, decisions=[name], index=self.index)
                if graph.incompatibilities(self.graph["nodes"][key], task):
                    self.assertIsNone(out["decisions"][name])
                    continue
                first = out["suggestions"][0]
                self.assertEqual(first["id"], key)
                self.assertIn(first["section"], [row["id"] for row in self.graph["sections"][key]])
                self.assertTrue(out["selection_required"])

    def test_order_dedup_and_budget(self):
        decisions = ["spacing-rhythm", "settings-save", "spacing-rhythm", "plot-alignment"]
        result = focus_sections(self.graph, "Check color contrast", {"permissions": []},
                                decisions=decisions, explain=True, index=self.index)
        self.assertEqual([row["id"] for row in result["suggestions"]],
                         list(result["decisions"].values()))
        self.assertEqual(len(result["suggestions"]), 3)
        for bad in (["guide.theme-design"], decisions + ["reveal"]):
            with self.assertRaises(ValueError):
                focus_sections(self.graph, "topic", {"permissions": []}, decisions=bad, index=self.index)

    def test_discovery_cannot_override_exclusions_or_constraints(self):
        task = {"permissions": []}
        name = "optical-observation"
        key = self.graph["retrieval_concepts"][name]["guides"][0]
        self.assertFalse(focus_sections(self.graph, "No glass", task, decisions=[name],
                                        index=self.index)["suggestions"])
        result = focus_sections(self.graph, "No glass; fix keyboard focus", task,
                                decisions=[name, "visible-focus"], index=self.index)
        self.assertIsNone(result["decisions"][name])
        self.assertIsNotNone(result["decisions"]["visible-focus"])
        with patch.dict(self.graph["nodes"][key], permission="not-granted"):
            result = focus_sections(self.graph, "what is refraction", task, decisions=[name],
                                    index=self.index)
        self.assertIsNone(result["decisions"][name])
        self.assertNotIn(key, [s["id"] for s in result["suggestions"]])
        self.assertEqual(result["blocked_guides"][key], ["authorization:not-granted"])
        self.assertEqual(task, {"permissions": []})

    def test_catalog_rejects_broken_facet_pair(self):
        original = graph.read

        def read(path):
            result = original(path)
            if path.name == "retrieval-concepts.json":
                result["concepts"]["settings-save"]["facets"] = [["input", "missing-facet"]]
            return result

        with patch.object(graph, "read", read), self.assertRaisesRegex(ValueError, "Invalid retrieval decision"):
            graph.compile_graph()
