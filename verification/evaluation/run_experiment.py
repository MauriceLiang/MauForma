#!/usr/bin/env python3
"""Prepare and execute isolated local Agent trials. No secrets are copied.
The adapter must actually isolate Agent context and record its own provenance.
This runner never labels a process, screenshot, or result independently verified.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import random
import signal
import shutil
import subprocess
import sys
import time
from pathlib import Path

ARMS=("no-skill","previous-skill","current-skill")

def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args],stderr=subprocess.STDOUT)

def revision(repo,ref):
    return git(repo,"rev-parse","--verify",ref+"^{commit}").decode().strip()

def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def write_json(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def prepare(config_path,out):
    cfg=read_json(config_path)
    schema = cfg.get("schema", 1)
    if type(schema) is not int or schema not in (1, 2):
        raise ValueError("Unsupported experiment configuration schema")
    target=Path(cfg["target_repo"]).resolve()
    skill=Path(cfg["skill_repo"]).resolve()
    out=out.resolve()
    if any(out.is_relative_to(p) for p in (target,skill)):
        raise ValueError("Experiment evidence must be outside both repositories")
    if out.exists():raise ValueError("Use a new output directory")
    for k in ("task","model_config","data_mode","isolation_method"):
        if not isinstance(cfg.get(k),str) or not cfg[k].strip():raise ValueError("Missing "+k)
    budget = cfg.get("budget")
    if schema == 2:
        policy = cfg.get("execution_policy")
        if (not isinstance(budget, dict) or not isinstance(budget.get("usage_policy"), str) or not budget["usage_policy"].strip()
                or not isinstance(policy, dict)
                or any(not isinstance(policy.get(k), str) or not policy[k].strip() for k in ("sandbox","approval","tools","network"))):
            raise ValueError("Require structured budget and execution policy")
    elif not isinstance(budget,str) or not budget.strip():
        raise ValueError("Missing budget")
    repeats=cfg.get("repeats",2)
    if type(repeats)!=int or not 2<=repeats<=20:raise ValueError("Require 2–20 runs per arm")
    timeout=budget.get("timeout_seconds") if schema==2 else cfg.get("timeout_seconds")
    if type(timeout)!=int or timeout<1:raise ValueError("Set a positive timeout_seconds")
    commands=cfg.get("commands",{})
    if set(commands)!=set(ARMS) or any(not isinstance(a,list) or not a or not all(isinstance(x,str) and x for x in a) for a in commands.values()):
        raise ValueError("Explicit executable argv required for each arm")
    for arm,argv in commands.items():
        if "{" in argv[0] or not shutil.which(argv[0]):raise ValueError("Agent adapter executable unavailable for "+arm)
    if schema == 2 and len({tuple(argv) for argv in commands.values()}) != 1:
        raise ValueError("All schema 2 arms must use the same adapter command")
    if not isinstance(cfg.get("seed",0),int):raise ValueError("Seed must be integer")
    baseline=revision(target,cfg["baseline_commit"])
    previous=revision(skill,cfg["previous_skill_revision"])
    current=revision(skill,cfg["current_skill_revision"])
    if previous==current:raise ValueError("Use distinct old and current Skill commits")
    prompt=Path(cfg["prompt_file"]).resolve()
    prompt.read_text(encoding="utf-8")
    out.mkdir(parents=True)
    (out/"prompt.txt").write_bytes(prompt.read_bytes())
    common={"baseline_commit":baseline,"prompt_hash":sha(out/"prompt.txt"),"model_config":cfg["model_config"],"budget":cfg["budget"],"data_mode":cfg["data_mode"]}
    if schema == 2:
        common["execution_policy"] = cfg["execution_policy"]
    schedule=[(arm,i+1) for arm in ARMS for i in range(repeats)]
    random.Random(cfg.get("seed",0)).shuffle(schedule)
    manifest={"schema":schema,"status":"INCOMPLETE",**common,"current_skill_revision":current,"previous_skill_revision":previous,
              "task":cfg["task"],"target_repo":str(target),"skill_repo":str(skill),"isolation_method":cfg["isolation_method"],
              "timeout_seconds":timeout,"commands":commands,"runs":[],"review":None,
              "blockers":["Independent execution and physical-device review pending"]}
    # Store plan before worktree creation so failures are visible, never a false complete state.
    write_json(out/"manifest.json",manifest)
    for arm,i in schedule:
        run_id=arm+"-"+str(i);folder=out/run_id;folder.mkdir()
        worktree=folder/"project";skilltree=folder/"skill"
        git(target,"worktree","add","--detach",str(worktree),baseline)
        skill_revision={"no-skill":"none","previous-skill":previous,"current-skill":current}[arm]
        if arm!="no-skill":git(skill,"worktree","add","--detach",str(skilltree),skill_revision)
        row={"id":run_id,"arm":arm,"session":None,"worktree":str(worktree),"skill_revision":skill_revision,
             "skill_path":str(skilltree) if arm!="no-skill" else "",**common,"state":"PREPARED"}
        manifest["runs"].append(row);write_json(out/"manifest.json",manifest)
    return manifest

def codex_metrics(path, process_completed=True):
    """Report totals only for a completed event stream with observed usage."""
    tokens = 0
    tool_calls = 0
    complete_turn = False
    usage_available = True
    session = None
    tool_types = {"command_execution", "mcp_tool_call", "web_search", "file_change", "tool_call"}
    with path.open(encoding="utf-8", errors="replace") as stream:
        for line in stream:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict):
                continue
            kind = event.get("type")
            if kind == "thread.started":
                session = event.get("thread_id")
            if kind in {"thread.started", "turn.started", "turn.failed", "item.started", "item.completed"}:
                complete_turn = False
            if kind == "item.completed":
                item = event.get("item")
                if isinstance(item, dict) and item.get("type") in tool_types:
                    tool_calls += 1
            if kind == "turn.completed":
                complete_turn = True
                usage = event.get("usage")
                if isinstance(usage, dict) and all(type(usage.get(k)) is int and usage[k] >= 0 for k in ("input_tokens", "output_tokens")):
                    tokens += usage["input_tokens"] + usage["output_tokens"]
                else:
                    usage_available = False
    complete = process_completed and complete_turn and isinstance(session, str) and bool(session.strip())
    return {"tokens": tokens if complete and usage_available else "UNAVAILABLE",
            "tool_calls": tool_calls if complete else "UNAVAILABLE", "observed_session": session}

def run_trial(out,run_id):
    out=out.resolve();path=out/"manifest.json";manifest=read_json(path)
    row=next((r for r in manifest["runs"] if r["id"]==run_id),None)
    if not row or row.get("state")!="PREPARED":raise ValueError("Only an unused prepared run can be executed")
    folder=out/run_id;worktree=Path(row["worktree"]);prompt=out/"prompt.txt"
    if sha(prompt)!=manifest["prompt_hash"] or revision(worktree,"HEAD")!=manifest["baseline_commit"] or git(worktree,"status","--porcelain").strip():
        raise ValueError("Prompt or target baseline changed")
    if row["skill_revision"]!="none" and (revision(Path(row["skill_path"]),"HEAD")!=row["skill_revision"] or git(Path(row["skill_path"]),"status","--porcelain").strip()):
        raise ValueError("Skill baseline changed")
    values={"worktree":str(worktree),"skill":row["skill_path"],"run_dir":str(folder),"prompt":str(prompt),"arm":row["arm"]}
    # Replace only the documented literal placeholders, never eval or shell.
    argv=[]
    for arg in manifest["commands"][row["arm"]]:
        for k,v in values.items():arg=arg.replace("{"+k+"}",v)
        argv.append(arg)
    if not argv[0]:raise ValueError("Missing adapter executable")
    # Each adapter gets a distinct context directory. It must use it to disable
    # global Skill injection and avoid resuming sessions; the runner cannot prove that.
    ctx=folder/"agent-context";ctx.mkdir()
    env={**os.environ,"MAUFORMA_EXPERIMENT_CONTEXT":str(ctx),"MAUFORMA_EXPERIMENT_SKILL":row["skill_path"],"MAUFORMA_EXPERIMENT_ARM":row["arm"]}
    effective_config = folder / "effective-config.json"
    if manifest["schema"] == 2:
        env["MAUFORMA_EXPERIMENT_CONFIG_EVIDENCE"] = str(effective_config)
    row["state"]="RUNNING";write_json(path,manifest)
    started=time.monotonic();code=None;failure=None
    transcript=folder/"stdout.jsonl";stderr=folder/"stderr.log"
    try:
        with prompt.open("rb") as stdin,transcript.open("wb") as stdout,stderr.open("wb") as err:
            with subprocess.Popen(argv, cwd=worktree, stdin=stdin, stdout=stdout, stderr=err,
                                  env=env, start_new_session=os.name == "posix") as process:
                try:
                    code = process.wait(timeout=manifest["timeout_seconds"])
                except (subprocess.TimeoutExpired, KeyboardInterrupt):
                    # The adapter can launch its own CLI and tools. Stop the trial group before collecting its diff.
                    try:
                        if os.name == "posix":
                            os.killpg(process.pid, signal.SIGKILL)
                        else:
                            process.kill()
                    except ProcessLookupError:
                        pass
                    raise
    except (OSError,subprocess.TimeoutExpired,KeyboardInterrupt) as e:failure=type(e).__name__
    row["elapsed_seconds"]=round(time.monotonic()-started,3)
    row["exit_code"]=code;row["execution_failure"]=failure
    if effective_config.is_file():
        row["effective_config_evidence"] = str(effective_config)
    row["transcript"]=str(transcript);row["transcript_sha256"]=sha(transcript) if transcript.is_file() else None
    if transcript.is_file():
        row.update(codex_metrics(transcript, process_completed=code == 0 and failure is None))
        row["session"]=row.get("observed_session")
    # Include added files in the diff on this disposable worktree without committing.
    untracked=git(worktree,"ls-files","--others","--exclude-standard","-z").split(b"\0")
    for raw in untracked:
        if raw:git(worktree,"add","-N","--",os.fsdecode(raw))
    diff=folder/"source.diff";diff.write_bytes(git(worktree,"diff","--binary","HEAD","--"))
    row["source_diff"]=str(diff);row["source_diff_sha256"]=sha(diff)
    row["state"]="EXECUTED_UNREVIEWED" if code==0 and not failure else "EXECUTION_FAILED"
    write_json(path,manifest)
    return row

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("prepare");a.add_argument("config",type=Path);a.add_argument("out",type=Path)
    a=sub.add_parser("run");a.add_argument("out",type=Path);a.add_argument("run_id")
    args=p.parse_args()
    try:
        result=prepare(args.config,args.out) if args.command=="prepare" else run_trial(args.out,args.run_id)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return int(result.get("state") == "EXECUTION_FAILED")
    except (ValueError,KeyError,OSError,subprocess.CalledProcessError) as e:
        print(str(e),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
