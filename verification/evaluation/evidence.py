"""Check actual local artifact files and summarize recorded experiments.
File hashes attest identity of bytes, not authenticity of device/reviewer claims.
"""
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from statistics import median

ARTIFACTS=("source_diff","transcript","before_capture","after_capture","interaction_evidence","build_evidence","workflow_evidence")

def hash_file(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def artifact_manifest(report,root):
    root=root.resolve();result={}
    keys = (*ARTIFACTS, "effective_config_evidence") if report.get("schema") == 2 else ARTIFACTS
    transcripts = set()
    for row in report.get("runs",[]):
        records={}
        for key in keys:
            raw=row.get(key)
            if not isinstance(raw,str) or not raw:raise ValueError("Missing artifact: "+str(row.get("id"))+" "+key)
            p=(root/raw).resolve()
            if not p.is_relative_to(root) or not p.is_file() or (key!="source_diff" and not p.stat().st_size):
                raise ValueError("Missing, empty or external artifact: "+key)
            records[key]={"path":p.relative_to(root).as_posix(),"sha256":hash_file(p),"bytes":p.stat().st_size}
        if report.get("schema") == 2:
            transcript = records["transcript"]["sha256"]
            if transcript in transcripts:
                raise ValueError("Distinct session transcripts required")
            transcripts.add(transcript)
        result[row["id"]]=records
    return result

def verify_artifacts(report,root):
    expected=report.get("artifact_manifest")
    if not isinstance(expected,dict):return ["Missing recorded artifact manifest"]
    try:actual=artifact_manifest(report,root)
    except (ValueError,OSError,KeyError) as e:return [str(e)]
    return [] if actual==expected else ["Artifact paths, sizes or hashes differ from recorded manifest"]

def summarize(report):
    groups=defaultdict(list)
    for row in report.get("runs",[]):groups[row["arm"]].append(row)
    ratings={r["run_id"]:r["dimensions"] for r in (report.get("review") or {}).get("ratings",[])}
    result={}
    for arm,rows in sorted(groups.items()):
        stats={"runs":len(rows),"functional_pass":sum(r.get("functional_status")=="PASS" and not r.get("hard_blockers") for r in rows)}
        for key in ("elapsed_seconds","tokens","tool_calls","rework_cycles"):
            values=[r[key] for r in rows if type(r.get(key)) in (int,float)]
            stats[key]={"median":median(values) if values else None,"observed":len(values),"total":len(rows)}
        rates = []
        for r in rows:
            observed = r.get("workflow_observations", {})
            if observed and "unobserved" not in observed.values():
                rates.append(sum(v == "met" for v in observed.values()) / len(observed))
        stats["workflow_adherence"] = {"median": median(rates) if rates else None,
                                       "observed": len(rates), "total": len(rows)}
        dimensions=defaultdict(list)
        for r in rows:
            for k,d in ratings.get(r["id"],{}).items():dimensions[k].append(d["score"])
        stats["ratings"]={k:{"median":median(v),"observed":len(v)} for k,v in dimensions.items()}
        result[arm]=stats
    return {"scope":"descriptive statistics of recorded trials; not causal or aesthetic certification","arms":result}
