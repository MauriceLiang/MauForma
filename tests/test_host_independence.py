"""Exercise the installed Skill in a caller's project with only Python available."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECKOUT_DIRECTORIES = (".github", "core", "engine", "examples", "index", "knowledge", "laboratory", "maps",
                        "resources", "tests", "verification", "workflows")


class HostIndependenceTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.workspace = Path(scratch.name) / "项目 work area"
        self.workspace.mkdir()
        self.skill = Path(scratch.name) / "独立 安装 MauForma"
        self.skill.mkdir()
        for path in CHECKOUT_DIRECTORIES:
            shutil.copytree(ROOT / path, self.skill / path,
                            ignore=shutil.ignore_patterns("__pycache__", "node_modules", ".DS_Store"))
        for name in ("SKILL.md", "README.md", "README.zh-CN.md", "ACKNOWLEDGMENTS.md"):
            shutil.copyfile(ROOT / name, self.skill / name)

        empty_bin = self.workspace / "empty-bin"
        empty_bin.mkdir()
        self.env = {key: os.environ[key] for key in ("SystemRoot", "WINDIR", "SYSTEMDRIVE") if key in os.environ}
        self.env.update(PATH=str(empty_bin), PYTHONUTF8="1")
        self.assertEqual(list(empty_bin.iterdir()), [])
        self.cli_path = (self.skill / "engine/mauforma.py").resolve()

    def cli(self, *args, ok=True, script=None):
        result = subprocess.run([sys.executable, "-B", str(script or self.cli_path), *map(str, args)],
                                cwd=self.workspace, env=self.env, text=True, encoding="utf-8", capture_output=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        return result

    def save(self, name, data):
        path = self.workspace / name
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return path

    def snapshot(self):
        return {path.relative_to(self.skill): hashlib.sha256(path.read_bytes()).digest()
                for path in self.skill.rglob("*") if path.is_file()}

    def test_cli_reads_and_advances_outside_a_read_only_install(self):
        initial = self.snapshot()
        if os.name != "nt":
            for path in [self.skill, *self.skill.rglob("*")]:
                mode = path.stat().st_mode & 0o777
                self.addCleanup(path.chmod, mode)
                path.chmod(mode & ~0o222)
        self.assertEqual(self.cli("validate")["status"], "PASS")
        task = {"intent": "review", "scope": "page", "query": "Inspect keyboard navigation and errors on the settings form",
                "framework": "react", "mode": "Operate", "signals": ["forms"]}
        result = self.cli("search", self.save("审查 任务.json", task))
        self.assertIn("design-audit", result["suggested_templates"])
        task["template"] = "design-audit"
        task_path = self.save("审查 任务.json", task)
        plan = self.cli("plan", task_path)
        self.assertFalse(plan["edit_authorized"])
        self.assertNotIn("implement", [s["id"] for s in plan["steps"]])
        self.assertEqual(plan["plan_id"], self.cli("plan", task_path)["plan_id"])
        plan_file = self.save("当前 计划.json", plan)
        state_file = self.save("状态 文件.json", self.cli("init", plan_file))
        step = self.cli("next", plan_file, state_file)
        self.assertEqual(step["step"]["id"], "investigate")
        for item in step["resources"]["read_now"]:
            guide = item["id"]
            sections = self.cli("sections", guide)
            self.assertTrue(sections)
            pages = self.cli("remaining", plan_file, state_file, guide, "--step", "investigate",
                             "--byte-budget", 24000)
            self.assertTrue(pages["text"].strip())
            self.assertIsNone(pages["next_cursor"])
            receipts = self.save("读取 回执.json", [pages["receipt"]])
            after_read = self.cli("read", plan_file, state_file, guide, "--step", "investigate",
                                  "--pages", receipts, "--require-bound-receipts")
            self.save(state_file.name, after_read)
        evidence = self.save("实际 证据.json", {"outputs": {key: "Portable CLI fixture"
                                                          for key in step["step"]["produces"]}})
        after = self.cli("complete", plan_file, state_file, "investigate", evidence)
        self.assertIn("investigate", after["completed"])
        self.save(state_file.name, after)
        self.assertNotIn("investigate", self.cli("next", plan_file, state_file)["ready_steps"])
        self.assertEqual(self.snapshot(), initial)

    def test_engine_regression_is_independent_of_research_status(self):
        validator = self.skill / "verification/evaluation/validate_experiment.py"
        report = self.skill / "verification/evaluation/experiment.template.json"
        self.assertEqual(self.cli(report, script=validator)["status"], "INCOMPLETE")
        self.assertEqual(self.cli("validate")["status"], "PASS")
        required_map = self.skill / "maps/quality.md"
        required_map.write_text("invalid map", encoding="utf-8")
        self.assertIn("Stale generated domain map", self.cli("validate", ok=False).stderr)
        self.assertEqual(self.cli(report, script=validator)["status"], "INCOMPLETE")

    def test_readme_links_route_to_the_same_skill_and_existing_references(self):
        for name in ("README.md", "README.zh-CN.md"):
            text = (self.skill / name).read_text(encoding="utf-8")
            links = re.findall(r"\]\(([^:/?#][^:#? )]*)(?:#[^)]*)?\)", text)
            with self.subTest(name=name):
                self.assertIn("SKILL.md", links)
                self.assertIn("core/WORKFLOW.md", links)
                self.assertEqual([path for path in links if not (self.skill / path).is_file()], [])
        self.assertEqual(list(self.skill.rglob("SKILL.md")), [self.skill / "SKILL.md"])
        entrypoint = (self.skill / "SKILL.md").read_text(encoding="utf-8")
        workflow = self.skill / "core/WORKFLOW.md"
        self.assertIn("core/WORKFLOW.md", entrypoint)
        self.assertIn("../SKILL.md", workflow.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
