"""Check local artifact files and summarize recorded applications and studies.
File hashes attest identity of bytes, not authenticity of device/reviewer claims.
"""
import hashlib
from collections import Counter, defaultdict
from statistics import median

ARTIFACTS=("source_diff","transcript","before_capture","after_capture","interaction_evidence","build_evidence","workflow_evidence")

def hash_file(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def artifact_record(root, raw, key, allow_empty=False):
    if not isinstance(raw,str) or not raw:
        raise ValueError("Missing artifact: " + key)
    p = (root / raw).resolve()
    if not p.is_relative_to(root) or not p.is_file() or (not allow_empty and not p.stat().st_size):
        raise ValueError("Missing, empty or external artifact: " + key)
    return {"path": p.relative_to(root).as_posix(), "sha256": hash_file(p), "bytes": p.stat().st_size}

def artifact_manifest(report,root):
    root=root.resolve();result={}
    if report.get("kind") == "application":
        return {
            "artifacts": {key: artifact_record(root, raw, key, key == "source_diff")
                          for key, raw in report["artifacts"].items()},
            "checks": {key: artifact_record(root, row["evidence"], key)
                       for key, row in report["checks"].items() if "evidence" in row},
        }
    schema = report.get("schema", 1)
    keys = ARTIFACTS
    if schema >= 2:
        keys = (*keys, "effective_config_evidence")
    if schema == 3:
        keys = (*keys, "session_evidence", "metrics_evidence")
    transcripts = set()
    for row in report.get("runs",[]):
        records = {key: artifact_record(root, row.get(key), key, key == "source_diff") for key in keys}
        if schema == 3:
            if "stderr" in row:
                records["stderr"] = artifact_record(root, row["stderr"], "stderr", allow_empty=True)
            for key in ("transcript", "source_diff", "stderr"):
                recorded = row.get(key + "_sha256")
                if recorded is not None and (key not in records or recorded != records[key]["sha256"]):
                    raise ValueError("Run artifact differs from recorded hash: " + key)
        if schema >= 2:
            transcript = records["transcript"]["sha256"]
            if transcript in transcripts:
                raise ValueError("Distinct session transcripts required")
            transcripts.add(transcript)
        result[row["id"]]=records
    if schema == 3:
        prompt = artifact_record(root, report["prompt"], "prompt")
        if prompt["sha256"] != report["prompt_hash"]:
            raise ValueError("Prompt does not match the pinned digest")
        order = artifact_record(root, report["review"]["order_evidence"], "review order")
        return {"shared": {"prompt": prompt, "review_order": order}, "runs": result}
    return result

def verify_artifacts(report,root):
    expected=report.get("artifact_manifest")
    if not isinstance(expected,dict):return ["Missing recorded artifact manifest"]
    try:actual=artifact_manifest(report,root)
    except (ValueError,OSError,KeyError) as e:return [str(e)]
    return [] if actual==expected else ["Artifact paths, sizes or hashes differ from recorded manifest"]

def summarize(report):
    if report.get("kind") == "application":
        return {"scope": "recorded product checks, without independent certification",
                "checks": dict(Counter(row["status"] for row in report["checks"].values())),
                "metrics": report.get("metrics", {})}
    groups=defaultdict(list)
    for row in report.get("runs",[]):groups[row["arm"]].append(row)
    ratings={r["run_id"]:r["dimensions"] for r in (report.get("review") or {}).get("ratings",[])}
    metrics = ("elapsed_seconds", "tokens", "tool_calls", "rework_cycles")
    unavailable = set()
    if report.get("schema") == 3:
        unavailable = {key for key in metrics if any(row.get(key, "UNAVAILABLE") == "UNAVAILABLE" for row in report["runs"])}
    result={}
    for arm,rows in sorted(groups.items()):
        stats={"runs":len(rows),"functional_pass":sum(r.get("functional_status")=="PASS" and not r.get("hard_blockers") for r in rows)}
        for key in metrics:
            values=[r[key] for r in rows if type(r.get(key)) in (int,float)]
            stats[key]={"median":median(values) if values and key not in unavailable else None,
                        "observed":len(values),"total":len(rows)}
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
