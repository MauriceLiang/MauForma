"""Aggregate local application checks without copying user text into the Skill."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import median

from evidence import verify_artifacts
from validate_experiment import METRICS, nonempty, validate

ACTIONS = {
    "knowledge": "Check for a missing rule and a counterexample before adding guidance.",
    "retrieval": "Replay the original request and check if the relevant source reached the brief.",
    "judgment": "Contrast two arrangements under the constraint that changed the decision.",
    "implementation": "Trace the behavior to its owner and replay the failing state.",
    "review": "Add the missed interaction or viewport to the rendered review.",
    "unknown": "Reproduce the failure before assigning a cause.",
}


def triage(paths, root):
    groups = defaultdict(list)
    seen = set()
    for number, path in enumerate(paths, 1):
        report = json.loads(path.read_text(encoding="utf-8"))
        if (not isinstance(report, dict) or report.get("kind") != "application"
                or report.get("status") != "EVIDENCE_RECORDED" or validate(report)):
            raise ValueError(f"Report {number} needs a complete, valid application record")
        if verify_artifacts(report, root):
            raise ValueError(f"Check report {number} against its original evidence manifest")
        fingerprint = report["artifact_manifest"]["artifacts"]["transcript"]["sha256"]
        key = (report["skill_revision"], report["intent"])
        identity = (key, fingerprint, report["task"], report["scope"])
        if identity in seen:
            raise ValueError(f"Duplicate task and transcript in report {number}")
        seen.add(identity)
        groups[key].append(report)

    result = []
    for (revision, intent), reports in sorted(groups.items()):
        checks, causes = Counter(), Counter()
        values = defaultdict(list)
        for report in reports:
            for row in report["checks"].values():
                checks[row["status"]] += 1
                if "feedback" in row:
                    feedback = row["feedback"]
                    if (row["status"] != "FAIL" or not isinstance(feedback, dict)
                            or not nonempty(feedback.get("cause")) or feedback["cause"] not in ACTIONS
                            or not all(nonempty(feedback.get(k)) for k in ("reason", "regression"))):
                        raise ValueError("Feedback requires a failed check, cause, reason and regression")
                    causes[feedback["cause"]] += 1
                elif row["status"] == "FAIL":
                    causes["unknown"] += 1
            for name, value in report.get("metrics", {}).items():
                if value != "UNAVAILABLE":
                    values[name].append(value)
        result.append({
            "revision": revision, "intent": intent, "applications": len(reports),
            "checks": dict(checks),
            "hypotheses": [{"cause": k, "checks": n, "next": ACTIONS[k]}
                           for k, n in causes.most_common()],
            "metrics": {k: {"observed": len(values[k]),
                            "median": median(values[k]) if values[k] else None} for k in METRICS},
        })
    return {"scope": "Local observations only. Causes are reviewer hypotheses.", "groups": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("reports", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(triage(args.reports, args.evidence_root), indent=2))
    except (ValueError, OSError, TypeError, KeyError) as exc:
        parser.error(str(exc))
