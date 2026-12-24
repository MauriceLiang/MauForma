"""Maintain usable task documentation after removing non-runtime historical artifacts.

Checks local Markdown links; it does not judge the aesthetic usefulness of a
design guide or the actual quality of Agent-generated UI.
"""
from __future__ import annotations

import re
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
FENCE = re.compile(r"^\s*`{3,}|^\s*~{3,}")
REMOVED = (
    "CHANGELOG.md",
    "SKILL.zh-CN.md",
    "knowledge/guides/upstream-reassessment.en.md",
    "knowledge/guides/upstream-reassessment.zh-CN.md",
    "knowledge/guides/i18n-runtime-validation.en.md",
    "knowledge/guides/source-analysis.md",
    "knowledge/guides/framework-mapping.md",
    "knowledge/guides/universal-applications.md",
    "laboratory/examples/prompts.md",
    "verification/tools/measure_prompt_budget.py",
)


def linked_paths(document: Path):
    inside_fence = False
    for line in document.read_text(encoding="utf-8").splitlines():
        if FENCE.match(line):
            inside_fence = not inside_fence
            continue
        if inside_fence:
            continue
        for raw in LINK.findall(line):
            address = raw.split("#", 1)[0].strip().strip("<>").split(" ", 1)[0]
            if not address or re.match(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)", address):
                continue
            yield unquote(address)


class ActiveDocumentationTests(unittest.TestCase):
    def test_documented_read_only_task_through_cli(self):
        guide = (ROOT / "core/WORKFLOW.md").read_text("utf-8")
        task = json.loads(re.search(r"```json\n(.*?)\n```", guide, re.S)[1])
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            cli = [sys.executable, str(ROOT / "engine/mauforma.py")]
            def run(*args):
                return json.loads(subprocess.check_output([*cli, *args], cwd=work))
            def save(name, value):
                (work / name).write_text(json.dumps(value), encoding="utf-8")
            save("task.json", task)
            task["template"], = run("search", "task.json")["suggested_templates"]
            save("task.json", task)
            plan = run("plan", "task.json")
            save("plan.json", plan)
            save("state.json", run("init", "plan.json"))
            args = ["plan.json", "state.json"]
            for step_id in ("investigate", "locate", "navigation-audit"):
                step = run("next", *args, "--step", step_id)
                while batch := step["resources"]["read_now"]:
                    save("state.json", run("read", *args, *[r["id"] for r in batch], "--step", step_id))
                    step = run("next", *args, "--step", step_id)
                save("evidence.json", {"outputs": {key: "CLI regression fixture" for key in step["step"]["produces"]}})
                save("state.json", run("complete", *args, step_id, "evidence.json"))
            self.assertEqual(run("next", *args)["ready_steps"], ["form-audit"])
            self.assertEqual(run("replan", *args, "task.json")["invalidated"], [])
            self.assertNotIn("navigation-audit", run("rewind", *args, "navigation-audit")["completed"])

    def test_historical_artifacts_are_absent(self):
        for item in REMOVED:
            with self.subTest(item=item):
                self.assertFalse((ROOT / item).exists(), item)
        self.assertFalse((ROOT / "resources/data/reference-source").exists())

    def test_all_local_markdown_links_point_to_existing_targets(self):
        # A preview/sample is still allowed, but its links must remain valid.
        broken = []
        for doc in sorted(ROOT.glob("*.md")) + sorted((ROOT / "knowledge/guides").rglob("*.md")) + sorted((ROOT / "laboratory/examples").rglob("*.md")):
            if "node_modules" in doc.relative_to(ROOT).parts:
                continue  # Third-party package docs are outside the project link contract.
            for ref in linked_paths(doc):
                target = (doc.parent / ref).resolve()
                if not target.is_relative_to(ROOT):
                    continue  # cross-repository reference rather than owned asset
                if not target.exists():
                    broken.append(f"{doc.relative_to(ROOT)} -> {ref}")
        self.assertEqual(broken, [], "\n".join(broken))

    def test_runtime_entrypoint_does_not_route_to_audit_logs(self):
        entry = (ROOT / "SKILL.md").read_text("utf-8")
        handbook = (ROOT / "knowledge/guides/execution-handbook.en.md").read_text("utf-8")
        for text in (entry, handbook):
            for item in REMOVED:
                self.assertNotIn(item, text, item)
        self.assertIn("knowledge/guides/semantic-boundaries.en.md", entry)
        self.assertIn("knowledge/guides/component-library-first-gate.md", entry)
        self.assertIn("knowledge/guides/browser-qa-protocol.md", entry)


if __name__ == "__main__":
    unittest.main()
