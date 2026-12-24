"""Exercise the public maintenance CLI with temporary synthetic evidence."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

EVAL = Path(__file__).resolve().parents[1] / "verification/evaluation"


class FeedbackTriageTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.report = {
            "schema": 1, "kind": "application", "status": "EVIDENCE_RECORDED",
            "skill_revision": "a"*40, "baseline_commit": "b"*40, "intent": "review",
            "task": "private", "scope": "private", "artifacts": {"transcript": "log", "metrics_evidence": "log"},
            "metrics": {"tokens": "UNAVAILABLE", "rework_cycles": 0},
            "checks": {"primary": {"status": "FAIL", "evidence": "capture",
                                   "feedback": {"cause": "judgment", "reason": "private", "regression": "private"}},
                       "other": {"status": "FAIL", "evidence": "capture"},
                       "mobile": {"status": "NOT_TESTED", "reason": "private"}}
        }
        for name in ("log", "capture"):
            (self.root / name).write_text("private", encoding="utf-8")
        self.path = self.root / "frozen.json"
        (self.root / "record.json").write_text(json.dumps(self.report), encoding="utf-8")
        subprocess.check_output([sys.executable, EVAL / "validate_experiment.py", self.root / "record.json",
                                 "--evidence-root", self.root, "--write-manifest", self.path])

    def cli(self, *extra, ok=True):
        proc = subprocess.run([sys.executable, EVAL / "triage.py", "--evidence-root", self.root,
                               self.path, *extra], capture_output=True, text=True)
        self.assertEqual(proc.returncode == 0, ok, proc.stderr)
        self.assertNotIn("private", proc.stdout)
        return json.loads(proc.stdout)["groups"] if ok else proc.stderr

    def test_counts_and_unavailable_costs(self):
        group, = self.cli()
        self.assertEqual(group["metrics"]["tokens"], {"observed": 0, "median": None})
        self.assertEqual(group["metrics"]["rework_cycles"], {"observed": 1, "median": 0})
        self.assertEqual(group["checks"], {"FAIL": 2, "NOT_TESTED": 1})
        self.assertEqual([h["cause"] for h in group["hypotheses"]], ["judgment", "unknown"])

    def test_duplicate_and_stale_evidence(self):
        self.assertIn("Duplicate", self.cli(self.path, ok=False))
        (self.root / "capture").write_text("changed", encoding="utf-8")
        self.assertIn("manifest", self.cli(ok=False))

    def test_no_attribution_to_passing_check(self):
        report = json.loads(self.path.read_text(encoding="utf-8"))
        report["checks"]["primary"]["status"] = "PASS"
        self.path.write_text(json.dumps(report), encoding="utf-8")
        self.assertIn("failed check", self.cli(ok=False))
