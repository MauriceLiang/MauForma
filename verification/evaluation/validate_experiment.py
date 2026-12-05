#!/usr/bin/env python3
"""Validate declared experimental provenance, never actual evidence truth."""
import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ARMS={"no-skill","previous-skill","current-skill"}
DIMENSIONS={"hierarchy","composition","alignment","shapeSpacing","typography","taskClarity","componentConsistency","visualCraft"}

def nonempty(x):
    return isinstance(x,str) and bool(x.strip())

def validate(report):
    if not isinstance(report,dict) or type(report.get("schema")) is not int or report["schema"] not in (1, 2):
        return ["Invalid schema"]
    if report.get("status")=="INCOMPLETE":
        return [] if isinstance(report.get("blockers"),list) and report["blockers"] and all(nonempty(x) for x in report["blockers"]) else ["Incomplete report needs blockers"]
    if report.get("status")!="EVIDENCE_RECORDED":return ["Unknown status"]
    errors=[]
    current = report["schema"] == 2
    shared=("baseline_commit","prompt_hash","model_config","budget","data_mode")
    if current:
        shared = (*shared, "execution_policy")
        for key in ("baseline_commit","current_skill_revision","previous_skill_revision","prompt_hash"):
            digits = 64 if key == "prompt_hash" else 40
            if not re.fullmatch(f"[0-9a-f]{{{digits}}}", str(report.get(key,""))):
                errors.append("Require pinned digest for " + key)
        budget = report.get("budget")
        if (not isinstance(budget,dict) or type(budget.get("timeout_seconds")) is not int
                or budget["timeout_seconds"] <= 0 or not nonempty(budget.get("usage_policy"))):
            errors.append("Require timeout and token/tool usage policy")
        policy = report.get("execution_policy")
        if not isinstance(policy,dict) or not all(nonempty(policy.get(k)) for k in ("sandbox","approval","tools","network")):
            errors.append("Require matched sandbox, approvals, tool permissions and network scope")
    for k in (*shared,"task","current_skill_revision","previous_skill_revision"):
        if not (current and k in {"execution_policy","budget"}) and not nonempty(report.get(k)):
            errors.append("Missing "+k)
    if report.get("current_skill_revision")==report.get("previous_skill_revision"):errors.append("Distinct skill revisions required")
    runs=report.get("runs",[])
    if not isinstance(runs,list) or any(not isinstance(r,dict) for r in runs):return errors+["Invalid runs"]
    checks = report.get("workflow_checks", [])
    if not isinstance(checks, list) or not all(nonempty(key) for key in checks) or len(set(checks)) != len(checks):
        return errors + ["Invalid shared workflow checklist"]
    if current and not checks:
        errors.append("Require a shared workflow checklist")
    counts=Counter(r.get("arm") for r in runs)
    if set(counts)!=ARMS or len(set(counts.values()))!=1 or min(counts.values(),default=0)<2:errors.append("Balanced three-arm experiment requires at least two runs per arm")
    for k in ("id","session","worktree"):
        values=[r.get(k) for r in runs]
        if not all(nonempty(v) for v in values) or len(set(values))!=len(values):errors.append("Distinct "+k+" required")
    devices=[]
    for r in runs:
        label=str(r.get("id"))
        if current or checks or "workflow_observations" in r:
            observations = r.get("workflow_observations")
            if (not checks or not isinstance(observations, dict) or set(observations) != set(checks)
                    or any(value not in ("met", "missed", "unobserved") for value in observations.values())):
                errors.append(label + ": score every shared workflow check")
        rework = r.get("rework_cycles", "UNAVAILABLE")
        if (current or rework != "UNAVAILABLE") and (type(rework) is not int or rework < 0):
            errors.append(label + ": invalid rework cycle count")
        if current and (not nonempty(r.get("effective_config_evidence"))
                        or (type(r.get("exit_code")) is not int and not nonempty(r.get("execution_failure")))):
            errors.append(label + ": require execution result and effective config evidence")
        for k in shared:
            if k not in r or r[k] != report.get(k):errors.append(label+": unmatched "+k)
        expected={"no-skill":"none","previous-skill":report.get("previous_skill_revision"),"current-skill":report.get("current_skill_revision")}.get(r.get("arm"))
        if r.get("skill_revision")!=expected:errors.append(label+": wrong skill revision")
        for k in ("source_diff","transcript","before_capture","after_capture","interaction_evidence","build_evidence","workflow_evidence"):
            if not nonempty(r.get(k)):errors.append(label+": missing "+k)
        if r.get("functional_status") not in {"PASS","FAIL"}:errors.append(label+": missing functional result")
        if not isinstance(r.get("hard_blockers"),list):errors.append(label+": missing hard blockers")
        for k in ("elapsed_seconds","tool_calls","tokens"):
            v=r.get(k)
            if not current and k in {"tokens","tool_calls"} and v=="UNAVAILABLE":continue
            if (type(v) not in (float,int) or v<0 or (type(v) is float and not math.isfinite(v))
                    or (k in {"tool_calls","tokens"} and type(v)!=int)):
                errors.append(label+": missing or invalid metric "+k)
        d=r.get("device",{})
        if not isinstance(d,dict) or d.get("kind")!="physical" or not all(nonempty(d.get(k)) for k in ("model","os","browser_build","viewport","scale","input","motion_setting","capture_provenance")):
            errors.append(label+": physical device evidence required")
        else:devices.append(tuple(d[k] for k in ("model","os","browser_build","viewport","scale","input","motion_setting")))
    if len(set(devices))>1:errors.append("Match device conditions within each experiment")
    review=report.get("review")
    if not isinstance(review,dict) or not nonempty(review.get("reviewer")) or review.get("blinded") is not True or not nonempty(review.get("order_evidence")):errors.append("Independent blinded review required")
    else:
        ratings=review.get("ratings",[])
        if not isinstance(ratings,list) or any(not isinstance(x,dict) for x in ratings):return errors+["Invalid ratings"]
        if Counter(x.get("run_id") for x in ratings)!=Counter(r.get("id") for r in runs):errors.append("Exactly one rating per run")
        for row in ratings:
            dimensions=row.get("dimensions",{})
            if not isinstance(dimensions,dict) or set(dimensions)!=DIMENSIONS:errors.append("Missing rating dimensions");continue
            for d in dimensions.values():
                if not isinstance(d,dict) or type(d.get("score"))!=int or not 0<=d["score"]<=4 or not nonempty(d.get("evidence")):errors.append("Invalid rating evidence")
    return errors

if __name__=="__main__":
    try:
        from evidence import artifact_manifest,verify_artifacts,summarize
        p=argparse.ArgumentParser(description=__doc__)
        p.add_argument("report",type=Path);p.add_argument("--evidence-root",type=Path)
        p.add_argument("--write-manifest",type=Path)
        a=p.parse_args()
        report=json.loads(a.report.read_text(encoding="utf-8"));errors=validate(report)
        if a.write_manifest:
            if not a.evidence_root or errors or report.get("status")!="EVIDENCE_RECORDED":raise ValueError("Manifest requires a structurally complete report and local evidence root")
            report["artifact_manifest"]=artifact_manifest(report,a.evidence_root)
            a.write_manifest.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        if a.evidence_root and report.get("status")=="EVIDENCE_RECORDED" and not errors:errors.extend(verify_artifacts(report,a.evidence_root))
        status = ("INVALID" if errors else "INCOMPLETE" if report["status"]=="INCOMPLETE"
                  else "LEGACY_EVIDENCE" if report["schema"]==1
                  else "ARTIFACTS_MATCH_NOT_CERTIFIED" if a.evidence_root else "STRUCTURE_VALID_NOT_CERTIFIED")
        print(json.dumps({"status":status,"errors":errors,"summary":summarize(report) if not errors and report["status"]=="EVIDENCE_RECORDED" else None},indent=2))
        sys.exit(bool(errors))
    except (OSError,ValueError,IndexError,TypeError,KeyError) as e:
        print(str(e),file=sys.stderr);sys.exit(2)
