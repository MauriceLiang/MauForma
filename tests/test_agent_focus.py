"""The active agent chooses addresses. The engine owns scope and evidence."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import graph
from agent_focus import focus_map, review_routes, route_focus, shortlist
from automatic import automatic_brief
from topic_search import TopicIndex


class AgentFocusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = {}
        cls.graph = graph.compile_graph(guide_lines=cls.lines)
        cls.topics = TopicIndex(cls.graph)
        cls.codes = {}
        cls.directories = []
        for code, key, direct, _ in focus_map(cls.graph):
            if direct:
                cls.codes.setdefault(key, []).append(code)
            else:
                cls.directories.append(code)

    def brief(self, query, routes, budget=4096):
        out = route_focus(self.graph, query, {"permissions": []}, routes, self.lines)
        result = automatic_brief(out, self.graph, self.lines, self.topics, budget)
        review_routes(result)
        return result

    def test_compact_index_preserves_addresses_and_eligible_sizes(self):
        entries = list(focus_map(self.graph, lines=self.lines, compact=True))
        self.assertTrue(entries)
        self.assertTrue(all(not row[2] for row in entries))
        keys = [row[0] for row in entries]
        short = list(focus_map(self.graph, keys, self.lines, compact=True))
        long = list(focus_map(self.graph, keys, self.lines))
        self.assertEqual([(k, o, v.split()[0]) for k, o, _, v in short],
                         [(k, o, v.split()[0]) for k, o, _, v in long])
        self.assertTrue(all("\n" not in v for _, _, _, v in short))

    def test_shortlist_addresses_route_to_real_prose(self):
        for query, owner in [("返回列表时恢复筛选和焦点", "navigation-architecture"),
                             ("fix stretched form fields and detached save buttons", "settings-form-layout-gate")]:
            rows = list(shortlist(self.graph, query, self.lines))
            self.assertLessEqual(len(rows), 6)
            self.assertLessEqual(sum(len(row.encode())+1 for row in rows), 1536)
            self.assertEqual(len({r.split()[0] for r in rows}), len(rows))
            code = next(r.split()[0] for r in rows if f"[{owner}]" in r)
            if owner == "settings-form-layout-gate":
                self.assertIn("Mixed settings layout", rows[0])
            brief = self.brief(query, [(code, query)])
            self.assertTrue(brief["goals"][0]["served"])
            self.assertEqual(brief["reading"][0]["id"], "guide." + owner)

    def test_generic_composition_and_copy_reach_different_instructions(self):
        for query, chapter in [
            ("去掉AI味，别像通用模板，做出品牌辨识度", "Break a generic layout"),
            ("This feels like a cookie-cutter template", "Break a generic layout"),
            ("不要宣传腔，文案太空洞", "Write for the moment"),
            ("Remove the generic copy and slogans", "Write for the moment"),
        ]:
            with self.subTest(query=query):
                rows = list(shortlist(self.graph, query, self.lines))
                self.assertIn(chapter, rows[0])
                code = rows[0].split()[0]
                brief = self.brief(query, [(code, query)])
                self.assertTrue(brief["goals"][0]["served"])
                self.assertEqual(brief["reading"][0]["id"], "guide.art-direction-critique")

    def test_visual_requests_reach_the_responsible_chapter(self):
        cases = [
            ("感觉不到任何的震撼和美感", "Recover a weak first impression", "first useful frame"),
            ("想让首屏更有视觉冲击力，别用动效", "Recover a weak first impression", "before choosing motion"),
            ("Give the first screen a wow factor", "Recover a weak first impression", "decisive crop"),
            ("Make this visually striking without using motion", "Recover a weak first impression", "first useful frame"),
            ("手机上首页大图的焦点被标题挡住", "Frame images across sizes", "smallest rectangle"),
            ("封面人脸刚好被标题挡住", "Frame images across sizes", "foreground selectors"),
            ("Hero image crops the subject on mobile", "Frame images across sizes", "subject focus"),
            ("这段文案一股AI味", "Write for the moment", "label aloud"),
            ("首页按钮太丑了，别用原生的", "Unify visible control surfaces", "mature controls"),
        ]
        for query, title, instruction in cases:
            with self.subTest(query=query):
                row = next(shortlist(self.graph, query, self.lines))
                self.assertIn(title, row)
                # Explicit quotes must exclude the refused effect.
                quote = query.split("，别用动效")[0].split(" without using")[0]
                brief = self.brief(query, [(row.split()[0], quote)])
                self.assertTrue(brief["goals"][0]["served"])
                self.assertIn(instruction, " ".join(r["text"] for r in brief["reading"]
                                                    if not r.get("supporting")))
                self.assertLessEqual(brief["text_bytes"], 4096)
                if quote != query:
                    self.assertTrue(brief["excluded_effects"])

    def test_consequence_takes_priority_over_incidental_widget_terms(self):
        cases = [
            ("手机上首图把人头裁了，标题又压在脸上", "Frame images across sizes", "eyes or mouth"),
            ("照片里的眼睛被导航挡住了", "Frame images across sizes", "eyes or mouth"),
            ("The headline covers the face in the hero shot", "Frame images across sizes", "eyes or mouth"),
            ("支付按钮按下去没反应，连点两次却扣了两笔", "Reconcile a repeated or uncertain action", "authoritative status"),
            ("点了两次确认订单结果下了两单", "Reconcile a repeated or uncertain action", "authoritative status"),
            ("The checkout spinner froze and I was charged twice", "Reconcile a repeated or uncertain action", "authoritative status"),
            ("按下付款好像没成功，刷新之后钱已经扣了", "Reconcile a repeated or uncertain action", "authoritative status"),
            ("做一个高级的手冲咖啡器具首页，别又是大字标语和三张卡片，要让人看懂这把壶为什么好用", "Make the product benefit visible", "Never simulate performance"),
            ("产品大图很好看，可我一眼看不出卖什么，也不知道下一步该干嘛", "Make the product benefit visible", "Never simulate performance"),
            ("别光告诉我快，让人看明白为什么值得买", "Make the product benefit visible", "Never simulate performance"),
            ("Show why this product is worth buying instead of listing generic features", "Make the product benefit visible", "Never simulate performance"),
            ("销售页和控制台别长得一样，但要一眼看出是同一个产品", "Carry identity across different tasks", "branding hidden"),
            ("进入动画很酷，但我每次返回都得等它播完才能点", "Let repeat visitors act immediately", "interrupt it"),
            ("拽动滑块时，我都看不到上面的预览", "Keep the live result in view", "Without scrolling back"),
        ]
        for query, title, instruction in cases:
            with self.subTest(query=query):
                row = next(shortlist(self.graph, query, self.lines))
                self.assertIn(title, row)
                quote = query if "，别又是" not in query else query.split("，")[-1]
                brief = self.brief(query, [(row.split()[0], quote)])
                self.assertTrue(brief["goals"][0]["served"])
                self.assertIn(instruction, " ".join(r["text"] for r in brief["reading"]
                                                    if not r.get("supporting")))
                self.assertLessEqual(brief["text_bytes"], 4096)

    def test_expressive_animation_is_still_discoverable(self):
        for query in ["做一个震撼的入场动画", "A dramatic cinematic entrance animation"]:
            with self.subTest(query=query):
                row = next(shortlist(self.graph, query, self.lines))
                self.assertIn("[expressive-motion-vocabulary]", row)

    def test_control_choice_paint_and_motion_reach_different_chapters(self):
        for query, title in [("组件要统一，杜绝原生绘制", "Unify visible control surfaces"),
                             ("选合适的组件", "Match the control to the decision"),
                             ("交互动效要跟手", "Move the result with the control")]:
            with self.subTest(query=query):
                row = next(shortlist(self.graph, query, self.lines))
                self.assertIn(title, row)
                brief = self.brief(query, [(row.split()[0], query)])
                self.assertTrue(brief["goals"][0]["served"])

    def test_shortlist_limits_and_empty_input(self):
        with self.assertRaises(ValueError):
            list(shortlist(self.graph, "  ", self.lines))
        self.assertEqual(list(shortlist(self.graph, "focus", self.lines, byte_limit=1)), [])
        cli = [sys.executable, str(ROOT / "engine/mauforma.py"), "decisions", "--shortlist"]
        output = subprocess.check_output([*cli, "返回列表时恢复筛选和焦点"], text=True)
        self.assertIn("Candidates only", output)
        self.assertIn("[navigation-architecture]", output)

    def test_cross_language_without_lexical_evidence(self):
        owner = "guide.durable-work"
        codes = self.codes[owner][:2]
        result = self.brief("甲乙，丙丁", [(",".join(codes), "甲乙")])
        self.assertEqual(result["unassigned_text"], ["，丙丁"])
        self.assertFalse(result["needs_review"])
        self.assertEqual(len(result["suggestions"]), 1)
        self.assertEqual({row["section"] for row in result["reading"]},
                         {g["section"] for g in result["goals"]})
        self.assertTrue(all(g["served"] for g in result["goals"]))
        for item in result["reading"]:
            start = int(item["source"].split("#L")[1]) - 1
            text = item["text"].splitlines()
            self.assertEqual(text, self.lines[owner][start:start + len(text)])

    def test_closed_catalog_and_quotes(self):
        for code, quote in [("wrong", "x"), (self.directories[0], "x"),
                            (next(iter(self.codes.values()))[0], "other")]:
            with self.assertRaises(ValueError):
                self.brief("x", [(code, quote)])
        expanded = list(focus_map(self.graph, self.directories[:1]))
        self.assertTrue(expanded)
        self.assertTrue(all(direct for _, _, direct, _ in expanded))

    def test_related_passages_use_spare_space_only(self):
        choices = self.codes["guide.durable-work"]
        query = "offline drafts and conflict resolution"
        routes = [(choices[0], "offline drafts")]
        full = self.brief(query, routes)
        direct = [r for r in full["reading"] if not r.get("supporting")]
        extra = [r for r in full["reading"] if r.get("supporting")]
        self.assertEqual(len(extra), 1)
        self.assertNotEqual(extra[0]["section"], direct[0]["section"])
        budget = sum(len(r["text"].encode()) for r in direct)
        limited = self.brief(query, routes, budget)
        self.assertEqual(limited["reading"], direct)
        self.assertEqual(limited["needs_review"], full["needs_review"])
        self.assertEqual(limited["unassigned_text"], full["unassigned_text"])

    def test_map_size_matches_complete_eligible_prose(self):
        code = self.codes["guide.durable-work"][0]
        _, _, _, summary = next(row for row in focus_map(self.graph, [code], self.lines)
                                if row[0] == code)
        brief = self.brief("甲乙", [(code, "甲乙")])
        self.assertEqual(summary.split()[0], f"{brief['text_bytes']}B")

    def test_expanded_lines_round_trip_and_share_one_copy(self):
        owner = "guide.durable-work"
        code = self.codes[owner][1]
        label = next(row[3] for row in focus_map(self.graph, [code], self.lines) if row[0] == code)
        first, second = label.splitlines()[1:3]
        pin, size, _ = second.split(maxsplit=2)
        n = int(pin[1:])
        budget = int(size[:-1])
        result = self.brief("a b", [(code + pin, "a"), (code + pin, "b")], budget)
        self.assertEqual(result["text_bytes"], budget)
        self.assertEqual(len(result["reading"]), 1)
        self.assertEqual(result["reading"][0]["text"], self.lines[owner][n-1] + "\n")
        self.assertFalse(result["needs_review"])
        routes = [(code + pin + "," + code + first.split()[0], "a")]
        partial = self.brief("a", routes, budget)
        self.assertEqual(partial["needs_review"], [2])
        self.assertEqual(partial["goals"][0]["requested_line"], n)
        self.assertFalse(self.brief("a", routes)["needs_review"])

    def test_pin_must_be_direct_prose_in_its_chapter(self):
        code = self.codes["guide.durable-work"][0]
        for suffix in ["@1", "@", "@0", "@-1", "@1@1", "@9999999"]:
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                self.brief("a", [(code + suffix, "a")])

    def test_absent_evidence_is_not_a_hit(self):
        query = "first second third fourth gap"
        codes = [choices[0] for choices in list(self.codes.values())[:4]]
        result = self.brief(query, list(zip(codes + ["?"], query.split())), 1)
        self.assertEqual(len(result["suggestions"]), 3)
        self.assertEqual(result["goals"][3]["status"], "deferred")
        self.assertEqual(result["needs_review"], [1, 2, 3, 4, 5])
        self.assertFalse(result["reading"])

    def test_denied_and_refused_routes_never_supply_text(self):
        owner = "guide.durable-work"
        code = self.codes[owner][0]
        with patch.dict(self.graph["nodes"][owner], permission="unavailable"):
            result = self.brief("help", [(code, "help")])
            self.assertFalse(result["reading"])
            self.assertEqual(result["goals"][0]["status"], "incompatible")
        result = self.brief("No glass; fix the layout", [(code, "No glass")])
        self.assertFalse(result["reading"])
        self.assertEqual(result["needs_review"], [1])

    def test_compound_prioritizes_independent_routes_with_one_shared_budget(self):
        codes = [chapters[0] for chapters in list(self.codes.values())[:5]]
        query = "alpha beta gamma delta"
        routes = list(zip(codes, query.split()))
        routes[0] = (codes[0] + "," + codes[4], "alpha")
        out = route_focus(self.graph, query, {"permissions": []}, routes, self.lines, compound=True)
        self.assertEqual([g["outcome"] for g in out["goals"]], [1, 2, 3, 4, 1])
        self.assertEqual(list(map(len, out["batches"])), [3, 1])
        self.assertEqual(out["goals"][-1]["status"], "deferred")
        brief = automatic_brief(out, self.graph, self.lines, self.topics, 512)
        review_routes(brief)
        self.assertLessEqual(sum(len(row["text"].encode()) for row in brief["reading"]), 512)
        self.assertIn(1, brief["review_outcomes"])
        self.assertEqual([r["quote"] for r in brief["evidence_by_outcome"]], query.split())
        self.assertIn(5, brief["evidence_by_outcome"][0]["unavailable"])
        for evidence in brief["evidence_by_outcome"]:
            for i in evidence["reading_indices"]:
                row = brief["reading"][i]
                self.assertFalse(row.get("supporting"))
                self.assertTrue(any(g["outcome"] == evidence["outcome"] and g["served"]
                                    and (row["id"], row["section"]) == (g["id"], g["section"])
                                    for g in brief["goals"]))
        self.assertEqual(brief["review_outcomes"], sorted({g["outcome"] for g in brief["goals"]
                                                          if not g["served"]}))

    def test_compound_repeated_or_unassigned_spans_cannot_expand_scope(self):
        codes = [chapters[0] for chapters in list(self.codes.values())[:5]]
        routes = [(code, "x") for code in codes] + [("?", word) for word in "abcd"]
        out = route_focus(self.graph, "x a b c d", {}, routes, self.lines, compound=True)
        self.assertEqual(len(out["suggestions"]), 3)
        self.assertEqual(out["goals"][-1]["status"], "unassigned")

    def test_cli_route_is_independent_of_other_selectors(self):
        code = self.codes["guide.durable-work"][0]
        cmd = [sys.executable, "-B", ROOT / "engine/mauforma.py", "search-sections",
               "offline", "--focus", "--route", code, "offline"]
        result = json.loads(subprocess.check_output(cmd + ["--brief"], cwd=ROOT.parent))
        self.assertTrue(result["goals"][0]["served"])
        for args in [[], ["--brief", "--selector-stdio"], ["--brief", "--intent", "other"]]:
            self.assertNotEqual(subprocess.run(cmd + args, capture_output=True).returncode, 0)
