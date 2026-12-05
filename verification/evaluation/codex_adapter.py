#!/usr/bin/env python3
"""Explicit local Codex adapter for the three-arm experiment.
Requires user-installed, user-authorized Codex and credentials. Never copies login state.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model",required=True)
    p.add_argument("--expect-version")
    p.add_argument("--reasoning-effort", choices=["low","medium","high","xhigh"])
    p.add_argument("--preflight", action="store_true", help="check CLI version and fresh-context sign-in status without starting a session")
    args=p.parse_args()
    codex=shutil.which("codex")
    if not codex:raise ValueError("Install and authorize Codex explicitly before the trial")
    if args.preflight:
        with tempfile.TemporaryDirectory(prefix="mauforma-codex-preflight-") as isolated:
            env = {**os.environ, "CODEX_HOME": isolated}
            version = subprocess.check_output([codex,"--version"], env=env, text=True).strip()
            if args.expect_version and version != args.expect_version:
                raise ValueError("Codex version differs from the pinned version")
            result = subprocess.run([codex,"login","status"],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        print(json.dumps({"cli_version":version,"isolated_login":result.returncode==0,"session_started":False}))
        return result.returncode
    arm=os.environ.get("MAUFORMA_EXPERIMENT_ARM")
    context=Path(os.environ["MAUFORMA_EXPERIMENT_CONTEXT"]).resolve()
    skill=os.environ.get("MAUFORMA_EXPERIMENT_SKILL","")
    if arm not in {"no-skill","previous-skill","current-skill"} or bool(skill)!=(arm!="no-skill"):
        raise ValueError("Invalid isolated arm context")
    if not context.is_dir() or any(context.iterdir()):raise ValueError("Require a fresh isolated context")
    # Reject project/ancestor skill injection rather than silently contaminating control.
    cwd=Path.cwd().resolve()
    for folder in (cwd,*cwd.parents):
        for relative in (".agents/skills",".codex/skills"):
            d=folder/relative
            if d.is_dir() and any(d.iterdir()):raise ValueError("Uncontrolled repository/ancestor skills: "+str(d))
    codex_home=context/"codex-home";codex_home.mkdir()
    if skill:
        source=Path(skill).resolve()
        if not (source/"SKILL.md").is_file():raise ValueError("Pinned Skill entrypoint missing")
        dest=codex_home/"skills"/"mauforma";dest.parent.mkdir()
        shutil.copytree(source,dest,ignore=shutil.ignore_patterns(".git","__pycache__"))
        (codex_home/"AGENTS.md").write_text("Apply the installed MauForma skill to the task. Read its SKILL.md and use its applicable guidance. Respect the same task scope and sandbox as the other trials.\n",encoding="utf-8")
    env={**os.environ,"CODEX_HOME":str(codex_home)}
    # No credentials are persisted by this adapter. Authentication must be provided
    # through a user-authorized noninteractive method supported by this Codex build.
    version=subprocess.run([codex,"--version"],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,check=True)
    if args.expect_version and version.stdout.strip() != args.expect_version:
        raise ValueError("Codex version differs from the pinned version")
    print(version.stdout.strip(),file=sys.stderr)
    help_text=subprocess.run([codex,"exec","--help"],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,check=True).stdout
    if any(flag not in help_text for flag in ("--json","--sandbox","--model")):
        raise ValueError("Installed Codex does not expose the required exec flags")
    argv=[codex,"--ask-for-approval","never","exec","--json","--sandbox","workspace-write","--model",args.model]
    if args.reasoning_effort is not None:
        argv.extend(["-c", "model_reasoning_effort=" + json.dumps(args.reasoning_effort)])
    if evidence := os.environ.get("MAUFORMA_EXPERIMENT_CONFIG_EVIDENCE"):
        Path(evidence).write_text(json.dumps({"cli_version":version.stdout.strip(),"argv":[*argv,"-"],
                                             "arm":arm,"isolated_home":True},indent=2)+"\n",encoding="utf-8")
    argv.append("-")
    return subprocess.run(argv,cwd=cwd,env=env,check=False).returncode
if __name__=="__main__":
    try:raise SystemExit(main())
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:
        print(str(e),file=sys.stderr);raise SystemExit(2)
