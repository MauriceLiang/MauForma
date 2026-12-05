import importlib.util
import json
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
        import tempfile
        module=load("runner","verification/evaluation/run_experiment.py")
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

    def test_artifact_hashes_detect_changes(self):
        import tempfile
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
        import subprocess
        import sys
        import tempfile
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
            fake="import sys,json;from pathlib import Path;assert sys.stdin.read()=='same prompt';Path('new.txt').write_text('fixture');print(json.dumps({'type':'thread.started','thread_id':'fixture-session'}));print(json.dumps({'type':'turn.completed','usage':{'input_tokens':2,'output_tokens':3}}))"
            cfg={"target_repo":str(target),"skill_repo":str(skill),"baseline_commit":baseline,"previous_skill_revision":old,"current_skill_revision":current,"task":"runner fixture","model_config":"fixture","budget":"fixture","data_mode":"fixture","isolation_method":"fixture process","prompt_file":str(prompt),"timeout_seconds":30,"commands":{a:[sys.executable,"-c",fake] for a in module.ARMS}}
            path=root/"config.json";path.write_text(json.dumps(cfg),"utf-8");out=root/"out"
            manifest=module.prepare(path,out)
            self.assertEqual(len(manifest["runs"]),6)
            self.assertTrue(all(r["session"] is None for r in manifest["runs"]))
            result=module.run_trial(out,"no-skill-1")
            self.assertEqual(result["state"],"EXECUTED_UNREVIEWED")
            self.assertEqual(result["tokens"],5)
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
