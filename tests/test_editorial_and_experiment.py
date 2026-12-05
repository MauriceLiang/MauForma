import importlib.util
from copy import deepcopy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

class ExperimentContractTests(unittest.TestCase):
    def test_workflow_and_rework_report_observed_denominators(self):
        summary = load("evidence", "verification/evaluation/evidence.py").summarize
        rows = [{"id":"one","arm":"current-skill","workflow_observations":{"a":"met","b":"missed"},"rework_cycles":0},
                {"id":"two","arm":"current-skill","workflow_observations":{"a":"met","b":"unobserved"}}]
        stats = summary({"runs":rows})["arms"]["current-skill"]
        self.assertEqual(stats["workflow_adherence"], {"median":0.5,"observed":1,"total":2})
        self.assertEqual(stats["rework_cycles"], {"median":0,"observed":1,"total":2})

    def test_metric_extraction_does_not_invent_usage(self):
        module=load("legacy_usage","verification/evaluation/optional/codex/convert_usage.py")
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"events.jsonl"
            f.write_text("unstructured output\\n","utf-8")
            self.assertEqual(module.codex_metrics(f)["tokens"],"UNAVAILABLE")
            self.assertEqual(module.codex_metrics(f)["tool_calls"],"UNAVAILABLE")
            rows=[{"type":"thread.started","thread_id":"session-1"},{"type":"item.completed","item":{"type":"command_execution"}},{"type":"turn.completed","usage":{"input_tokens":8,"output_tokens":3}}]
            f.write_text("\n".join(json.dumps(x) for x in rows),"utf-8")
            self.assertEqual(module.codex_metrics(f),{"tokens":11,"tool_calls":1,"observed_session":"session-1"})
            f.write_text(json.dumps(rows[0]), encoding="utf-8")
            self.assertEqual(module.codex_metrics(f)["tool_calls"], "UNAVAILABLE")
            f.write_text("\n".join(json.dumps(x) for x in [*rows, {"type":"turn.started"}]), encoding="utf-8")
            self.assertEqual(module.codex_metrics(f)["tokens"], "UNAVAILABLE")
            f.write_text("\n".join(json.dumps(x) for x in (rows[0], rows[-1])), encoding="utf-8")
            self.assertEqual(module.codex_metrics(f)["tool_calls"], 0)
            self.assertEqual(module.codex_metrics(f, process_completed=False)["tool_calls"], "UNAVAILABLE")

    def test_runner_template_has_balanced_arms(self):
        module=load("runner","verification/evaluation/run_experiment.py")
        cfg=json.loads((ROOT/"verification/evaluation/runner-config.template.json").read_text("utf-8"))
        self.assertEqual(set(cfg["commands"]),set(module.ARMS))
        self.assertGreaterEqual(cfg["repeats"],2)
        self.assertEqual(len({tuple(command) for command in cfg["commands"].values()}), 1)
        self.assertGreater(cfg["budget"]["timeout_seconds"], 0)

    def test_current_experiment_requires_workflow_results_and_finite_metrics(self):
        module=load("experiment","verification/evaluation/validate_experiment.py")
        report={"schema":2,"status":"EVIDENCE_RECORDED","runs":[{"id":"one","arm":"current-skill",
                                                               "elapsed_seconds":float("nan")}]}
        errors=module.validate(report)
        self.assertTrue(any("elapsed_seconds" in error for error in errors))
        self.assertTrue(any("workflow check" in error for error in errors))
        self.assertTrue(any("rework" in error for error in errors))

    def test_application_import_preserves_unobserved_usage_and_check_failures(self):
        validator = ROOT / "verification/evaluation/validate_experiment.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report_path = root / "application.json"
            sealed = root / "with-hashes.json"
            (root / "work.log").write_text("application fixture", encoding="utf-8")
            (root / "check.log").write_text("failed fixture check", encoding="utf-8")
            (root / "source.diff").write_text("", encoding="utf-8")
            report = {"kind": "application", "schema": 1, "status": "EVIDENCE_RECORDED",
                      "intent": "implementation", "task": "Fixture task", "scope": "Settings only",
                      "baseline_commit": "1" * 40, "skill_revision": "2" * 40,
                      "artifacts": {"transcript": "work.log", "source_diff": "source.diff"},
                      "checks": {"save": {"status": "FAIL", "evidence": "check.log"},
                                 "native-picker": {"status": "NOT_TESTED", "reason": "device unavailable"}},
                      "metrics": {"tokens": "UNAVAILABLE"}}
            report_path.write_text(json.dumps(report), encoding="utf-8")

            def validate(path, *args):
                return subprocess.run([sys.executable, str(validator), str(path), "--evidence-root",
                                       str(root), *args], cwd=root, text=True, capture_output=True)

            result = validate(report_path, "--write-manifest", str(sealed))
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["kind"], "application")
            self.assertEqual(data["summary"]["checks"], {"FAIL": 1, "NOT_TESTED": 1})
            self.assertEqual(data["summary"]["metrics"]["tokens"], "UNAVAILABLE")
            self.assertNotIn("artifact_manifest", json.loads(report_path.read_text(encoding="utf-8")))
            self.assertEqual(validate(sealed).returncode, 0)
            self.assertNotEqual(validate(report_path, "--write-manifest", str(report_path)).returncode, 0)
            (root / "check.log").write_text("different bytes", encoding="utf-8")
            self.assertNotEqual(validate(sealed).returncode, 0)
            self.assertNotEqual(validate(sealed, "--write-manifest", str(root / "resealed.json")).returncode, 0)
            report["metrics"]["tokens"] = 0
            report_path.write_text(json.dumps(report), encoding="utf-8")
            self.assertIn("Observed metrics need supporting records", validate(report_path).stdout)

    def study_fixture(self):
        report = json.loads((ROOT / "verification/evaluation/experiment.template.json").read_text(encoding="utf-8"))
        report.update(status="EVIDENCE_RECORDED", task="Fixture comparison", baseline_commit="1" * 40,
                      previous_skill_revision="2" * 40, current_skill_revision="3" * 40, prompt_hash="4" * 64,
                      prompt="prompt.txt", data_mode="fixture", model_config="fixed evaluation fixture")
        revisions = {"no-skill": "none", "previous-skill": "2" * 40, "current-skill": "3" * 40}
        dimensions = load("experiment", "verification/evaluation/validate_experiment.py").DIMENSIONS
        report["review"] = {"reviewer": "fixture reviewer", "blinded": True, "order_evidence": "order.log", "ratings": []}
        for arm, rev in revisions.items():
            for run in range(2):
                run_id = f"{arm}-{run}"
                row = {key: report[key] for key in ("baseline_commit", "prompt_hash", "model_config", "budget",
                                                     "data_mode", "execution_policy")}
                row.update(id=run_id, arm=arm, session=f"session-{run_id}", worktree=f"worktree-{run_id}",
                           skill_revision=rev, mauforma_exposed=arm != "no-skill", execution_result="COMPLETED",
                           functional_status="PASS", hard_blockers=[], elapsed_seconds=10, tokens="UNAVAILABLE",
                           tool_calls=2, rework_cycles=0,
                           workflow_observations={key: "met" for key in report["workflow_checks"]},
                           device={"kind": "physical", **{key: "fixture" for key in ("model", "os", "browser_build",
                                   "viewport", "scale", "input", "motion_setting", "capture_provenance")}})
                for key in ("source_diff", "transcript", "before_capture", "after_capture", "interaction_evidence",
                            "build_evidence", "workflow_evidence", "effective_config_evidence", "metrics_evidence", "session_evidence"):
                    row[key] = f"{run_id}-{key}"
                report["runs"].append(row)
                report["review"]["ratings"].append({"run_id": run_id, "dimensions": {
                    key: {"score": 3, "evidence": "fixture rating"} for key in dimensions}})
        return report

    def test_neutral_study_rejects_pollution_mismatched_policy_and_missing_metrics(self):
        validate = load("experiment", "verification/evaluation/validate_experiment.py").validate
        store = load("evidence", "verification/evaluation/evidence.py")
        report = self.study_fixture()
        self.assertEqual(validate(report), [])
        report["runs"][0]["tokens"] = 40
        stats = store.summarize(report)["arms"]["no-skill"]["tokens"]
        self.assertEqual(stats, {"median": None, "observed": 1, "total": 2})
        for key, value, expected in (
            ("mauforma_exposed", True, "inconsistent MauForma exposure"),
            ("skill_revision", "3" * 40, "wrong skill revision"),
            ("session", report["runs"][1]["session"], "Distinct session"),
            ("execution_policy", {"tools": "different"}, "unmatched execution_policy"),
            ("tokens", -1, "missing or invalid metric tokens"),
            ("session_evidence", "", "require session"),
        ):
            with self.subTest(key=key):
                changed = deepcopy(report)
                changed["runs"][0][key] = value
                self.assertTrue(any(expected in error for error in validate(changed)))
        report["metric_protocol"]["tokens"]["required"] = True
        self.assertTrue(any("missing or invalid metric tokens" in error for error in validate(report)))

    def test_study_artifacts_bind_original_prompt_and_review_order(self):
        validate = load("experiment", "verification/evaluation/validate_experiment.py").validate
        store = load("evidence", "verification/evaluation/evidence.py")
        report = self.study_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            prompt = root / report["prompt"]
            prompt.write_text("one fixed task", encoding="utf-8")
            report["prompt_hash"] = store.hash_file(prompt)
            (root / report["review"]["order_evidence"]).write_text("blinded queue fixture", encoding="utf-8")
            for row in report["runs"]:
                row["prompt_hash"] = report["prompt_hash"]
                for key in (*store.ARTIFACTS, "effective_config_evidence", "session_evidence", "metrics_evidence"):
                    (root / row[key]).write_text(row[key], encoding="utf-8")
            self.assertEqual(validate(report), [])
            report["artifact_manifest"] = store.artifact_manifest(report, root)
            self.assertEqual(store.verify_artifacts(report, root), [])
            prompt.write_text("a different task", encoding="utf-8")
            self.assertEqual(store.verify_artifacts(report, root), ["Prompt does not match the pinned digest"])

    def test_legacy_reports_keep_strict_metric_and_artifact_rules(self):
        validate = load("experiment", "verification/evaluation/validate_experiment.py").validate
        store = load("evidence", "verification/evaluation/evidence.py")
        report = self.study_fixture()
        del report["kind"]
        report["schema"] = 2
        self.assertTrue(any("missing or invalid metric tokens" in error for error in validate(report)))
        for row in report["runs"]:
            row.update(tokens=1, exit_code=0)
        self.assertEqual(validate(report), [])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for row in report["runs"]:
                for key in (*store.ARTIFACTS, "effective_config_evidence"):
                    (root / row[key]).write_text(row[key], encoding="utf-8")
            report["artifact_manifest"] = store.artifact_manifest(report, root)
            self.assertEqual(store.verify_artifacts(report, root), [])
            source, changed = (root / row["transcript"] for row in report["runs"][:2])
            changed.write_bytes(source.read_bytes())
            self.assertEqual(store.verify_artifacts(report, root), ["Distinct session transcripts required"])
        report["schema"] = 1
        report["budget"] = "legacy limit"
        for row in report["runs"]:
            row.update(budget=report["budget"], tokens="UNAVAILABLE")
        self.assertEqual(validate(report), [])

    def test_artifact_hashes_detect_changes(self):
        module=load("evidence","verification/evaluation/evidence.py")
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);row={"id":"one"}
            for k in module.ARTIFACTS:
                (root/k).write_text(k,"utf-8");row[k]=k
            report={"runs":[row]}
            report["artifact_manifest"]=module.artifact_manifest(report,root)
            self.assertEqual(module.verify_artifacts(report,root),[])
            (root/"transcript").write_text("changed","utf-8")
            self.assertTrue(module.verify_artifacts(report,root))
            row["transcript"]="../external"
            self.assertTrue(module.verify_artifacts(report,root))

    def test_runner_worktree_and_transcript_integration(self):
        # Synthetic executable exercises the runner only; not an Agent evaluation.
        module=load("runner","verification/evaluation/run_experiment.py")
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            def repo(name):
                p=root/name;p.mkdir()
                def git(*args):return subprocess.check_output(["git","-C",str(p),*args],stderr=subprocess.STDOUT).decode().strip()
                git("init");git("config","user.email","fixture@example.invalid");git("config","user.name","Fixture")
                (p/"base.txt").write_text("baseline","utf-8");git("add",".");git("commit","-m","baseline")
                return p,git
            target,tgit=repo("target");skill,sgit=repo("skill")
            baseline=tgit("rev-parse","HEAD");old=sgit("rev-parse","HEAD")
            (skill/"SKILL.md").write_text("fixture skill","utf-8");sgit("add",".");sgit("commit","-m","current")
            current=sgit("rev-parse","HEAD")
            prompt=root/"prompt.txt";prompt.write_text("same prompt","utf-8")
            fake="""
import json, subprocess, sys
from pathlib import Path
assert sys.stdin.read() == 'same prompt'
Path('new.txt').write_text('fixture')
subprocess.run(['git', 'add', 'new.txt'], check=True)
subprocess.run(['git', 'commit', '-qm', 'fixture change'], check=True)
print('note from arbitrary command', file=sys.stderr)
print(json.dumps({'type':'thread.started','thread_id':'fixture-session'}))
print(json.dumps({'type':'turn.completed','usage':{'input_tokens':2,'output_tokens':3}}))
"""
            cfg={"target_repo":str(target),"skill_repo":str(skill),"baseline_commit":baseline,"previous_skill_revision":old,"current_skill_revision":current,"task":"runner fixture","model_config":"fixture","budget":"fixture","data_mode":"fixture","isolation_method":"fixture process","prompt_file":str(prompt),"timeout_seconds":30,"commands":{a:[sys.executable,"-c",fake] for a in module.ARMS}}
            path=root/"config.json";path.write_text(json.dumps(cfg),"utf-8");out=root/"out"
            manifest=module.prepare(path,out)
            self.assertEqual(len(manifest["runs"]),6)
            self.assertTrue(all(r["session"] is None for r in manifest["runs"]))
            result=module.run_trial(out,"no-skill-1")
            self.assertEqual(result["state"],"EXECUTED_UNREVIEWED")
            self.assertIsNone(result["session"])
            self.assertEqual(result["tokens"],"UNAVAILABLE")
            self.assertEqual(result["tool_calls"],"UNAVAILABLE")
            self.assertIn('fixture-session',Path(result["transcript"]).read_text("utf-8"))
            self.assertEqual(Path(result["stderr"]).read_text("utf-8"),"note from arbitrary command\n")
            self.assertEqual(module.sha(Path(result["stderr"])),result["stderr_sha256"])
            self.assertIn("new.txt",Path(result["source_diff"]).read_text("utf-8"))
            self.assertEqual(json.loads((out/"manifest.json").read_text("utf-8"))["status"],"INCOMPLETE")
            self.assertFalse((target/"new.txt").exists())
            with self.assertRaises(ValueError):module.run_trial(out,"no-skill-1")

            if sys.platform != "win32":
                # A timed-out adapter must not leave a child modifying the assessed worktree.
                import time
                child = "import time,pathlib;time.sleep(1.5);pathlib.Path('late.txt').touch()"
                adapter = "import subprocess,sys;subprocess.run([sys.executable,'-c',sys.argv[1]])"
                manifest = module.read_json(out/"manifest.json")
                manifest["timeout_seconds"] = 1
                manifest["commands"]["no-skill"] = [sys.executable,"-c",adapter,child]
                module.write_json(out/"manifest.json",manifest)
                timed_out = module.run_trial(out,"no-skill-2")
                self.assertEqual(timed_out["execution_failure"], "TimeoutExpired")
                self.assertEqual(timed_out["state"], "EXECUTION_FAILED")
                time.sleep(1)
                self.assertFalse((Path(timed_out["worktree"])/"late.txt").exists())

    def test_incomplete_template_never_certifies(self):
        module=load("experiment","verification/evaluation/validate_experiment.py")
        report=json.loads((ROOT/"verification/evaluation/experiment.template.json").read_text("utf-8"))
        self.assertEqual(module.validate(report),[])
        self.assertTrue(module.validate({**report,"blockers":[]}))
        self.assertTrue(module.validate({**report,"status":"EVIDENCE_RECORDED"}))
