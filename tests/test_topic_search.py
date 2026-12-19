"""The same topic index drives direct lookup and focused discovery."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))

import graph
from section_search import build_section_index, focus_sections, search_sections
from semantic_search import SemanticIndex, fingerprint, best_per_guide
from topic_search import TopicIndex, features, topic_rows


class TopicSearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = graph.compile_graph()

    def test_language_pairs_and_repetition_are_one_vote(self):
        topics = {str(i): [["sample", "示例"]] for i in range(10)}
        topics["0"] = [["arrange", "整体安排"]]
        index = TopicIndex({"guide_topics": topics, "sections": {}})
        score, terms, _ = index.search("整体安排")["0"]
        self.assertEqual(terms, ["整体安排"])
        self.assertEqual(index.search("整体安排，整体安排")["0"][0], score)
        self.assertEqual(features("arranged arranged"), features("arranged"))
        self.assertEqual(index.search("arrange")["0"][0], score)
        self.assertFalse(index.search("the and or"))

    def test_sibling_chapters_cannot_change_owner_rarity(self):
        topics = {str(i): [["sample", "示例"]] for i in range(10)}
        topics["0"] = [["pin records", "固定记录", "s-first"]]
        base = TopicIndex({"guide_topics": topics, "sections": {}})
        topics["0"].append(["pin records", "固定记录", "s-second"])
        expanded = TopicIndex({"guide_topics": topics, "sections": {}})
        self.assertEqual(base.idf, expanded.idf)
        for query in ("pin records", "固定记录"):
            hits = expanded.search(query)
            self.assertEqual(hits["0#s-second"], hits["0#s-first"])
            self.assertEqual(base.search(query)["0#s-first"], hits["0#s-first"])
        topics["1"].append(["pin records", "固定记录"])
        other = TopicIndex({"guide_topics": topics, "sections": {}})
        self.assertLess(other.idf["pin"], base.idf["pin"])

    def test_phrase_evidence_requires_order_and_does_not_double_count(self):
        index = TopicIndex({"sections": {}, "chapter_vocabulary": {
            "one": {"entry": "bring_to_front bring"},
            "two": {"alt": "front"},
        }})
        together = index.grounded("Bring to front; bring-to-front")
        self.assertEqual(list(together), [("one", "entry")])
        self.assertEqual(len(together["one", "entry"]), 1)
        self.assertEqual(together, index.grounded("bring to front"))
        self.assertNotEqual(together, index.grounded("bring to, front"))
        self.assertNotEqual(together, index.grounded("front to bring"))

    def test_matching_a_more_specific_han_term_replaces_its_subwords(self):
        index = TopicIndex({"sections": {}, "chapter_vocabulary": {
            "one": {"entry": "恢复进度 进度"},
            "two": {"alternate": "恢复"},
        }})
        specific = index.grounded("请恢复进度")
        self.assertEqual(list(specific), [("one", "entry")])
        self.assertEqual(list(specific["one", "entry"]), ["恢复进度"])

    def test_topics_change_index_identity_and_have_complete_coverage(self):
        rows = list(topic_rows(self.graph))
        self.assertNotEqual(fingerprint(rows), fingerprint(rows[1:]))
        original = graph.read

        def read(path):
            obj = original(path)
            if path.name == "guide-topics.json":
                obj.pop(next(iter(obj)))
            return obj

        with patch.object(graph, "read", read), self.assertRaisesRegex(ValueError, "Guide topics"):
            graph.compile_graph()

    def test_vector_only_match_and_permission_boundary(self):
        task = {"permissions": []}
        key = "guide.durable-work"
        text = "xxyy rrttoo"
        provider = Mock()
        provider.search.return_value = {text: {key: 22}}
        index = build_section_index(self.graph, semantic=provider)
        hits = search_sections(self.graph, text, task, index=index, explain=True)
        self.assertEqual(hits[0]["id"], key)
        self.assertEqual(hits[0]["ranking"]["topic_evidence"]["similarity_bonus"], 22)
        result = focus_sections(self.graph, text, task, index=index)
        self.assertEqual(result["suggestions"][0]["id"], key)
        self.assertTrue(result["selection_required"])
        with patch.dict(self.graph["nodes"][key], permission="unavailable"):
            result = focus_sections(self.graph, text, task, index=index)
            self.assertFalse(result["suggestions"])
            self.assertIn(key, result["blocked_guides"])
        self.assertEqual(task, {"permissions": []})
        provider.reset_mock()
        self.assertFalse(search_sections(self.graph, "No glass", task, index=index))
        search_sections(self.graph, text, task, lexical_only=True, index=index)
        provider.search.assert_not_called()

    def test_semantic_calibration_has_one_peak_per_owner(self):
        keys = ["guide.a#s-one", "guide.b", "guide.a#s-two", "guide.c#s-three"]
        scores = [.3, .5, .7, .2]
        self.assertEqual(best_per_guide(keys, scores), [2, 1, 3])
        # A duplicate or weaker translation cannot change the calibration pool.
        self.assertEqual(best_per_guide(keys + ["guide.a", "guide.b#s-four"],
                                        scores + [.7, .1]), [2, 1, 3])
        self.assertEqual(best_per_guide([], []), [])

    def test_reject_wrong_model_before_importing_optional_runtime(self):
        with TemporaryDirectory() as directory:
            (Path(directory) / "model.onnx").write_bytes(b"other revision")
            with self.assertRaisesRegex(ValueError, "model.onnx"):
                SemanticIndex(self.graph, directory)
