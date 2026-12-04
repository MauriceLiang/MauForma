#!/usr/bin/env python3
"""Evidence-aware reference routing. Suggestions are not authorization or validation."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "resources/data" / "reference-routing.json"
MODES = ("Operate", "Read", "Persuade", "Experience")
INTENTS = ("shape", "polish", "review", "fidelity", "fix")
PERMISSIONS = ("optics", "expressive-motion", "creative-scene")


def load_catalog():
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def unique(items):
    return list(dict.fromkeys(items))


def matched(text, alias):
    # English word boundaries; Chinese phrases can occur inside unsegmented sentences.
    if alias.isascii():
        return re.search(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", text) is not None
    return alias in text


def lookup(query, *, stage=None, limit=8, catalog=None):
    """Search a specific reference without dumping the entire index."""
    db = catalog if catalog is not None else load_catalog()
    q = query.casefold().strip()
    if not q:
        return []
    terms = re.findall(r"[a-z0-9]+|[\u3400-\u9fff]+", q)
    candidates = []
    for r in db["routes"]:
        hits = [a for a in r["aliases"] if matched(q, a.casefold())]
        for path in [r["primary"], *r["related"]]:
            name = path.removeprefix("knowledge/guides/").removesuffix(".md").replace("-", " ").replace("/", " ")
            exact = q == name or q == path.casefold() or q == r["id"]
            name_hits = [t for t in terms if matched(name, t)]
            score = (20 if exact else 0) + 4 * len(name_hits)
            if path == r["primary"]:
                score += 3 * len(hits)
            if score:
                candidates.append({"path": path, "route": r["id"], "score": score,
                                   "stage_fit": stage is None or stage in r["stages"],
                                   "permission": r.get("permission"), "matches": unique(hits + name_hits)})
    for path in db["lookup_only"]:
        name = path.removeprefix("knowledge/guides/").removesuffix(".md").replace("-", " ")
        hits = [t for t in terms if matched(name, t)]
        if hits or q == path.casefold():
            candidates.append({"path": path, "route": "lookup-only", "score": 4 * len(hits) + (20 if q == path.casefold() else 0),
                               "stage_fit": True, "permission": None, "matches": hits})
    candidates.sort(key=lambda x: (-x["score"], not x["stage_fit"], x["path"], x["route"]))
    results, seen = [], set()
    for item in candidates:
        if item["path"] not in seen:
            results.append(item)
            seen.add(item["path"])
        if len(results) >= limit:
            break
    return results


def plan(*, stage, intent, mode=None, framework=None, signals=(), exclude=(),
         allowed=(), loaded=(), query="", broad=False, catalog=None,
         craft_facets=(), study_media=(), study_gpu=False):
    db = catalog if catalog is not None else load_catalog()
    routes = {r["id"]: r for r in db["routes"]}
    if stage not in db["stages"] or intent not in INTENTS:
        raise ValueError("Unknown stage or intent")
    if mode is not None and mode not in MODES:
        raise ValueError("Unknown mode")
    if framework is not None and framework not in db["frameworks"]:
        raise ValueError("Unknown framework")
    signals, exclude, allowed, loaded = map(unique, (signals, exclude, allowed, loaded))
    if (set(signals) | set(exclude)) - routes.keys():
        raise ValueError("Unknown signal or exclusion; inspect --list")
    if set(signals) & set(exclude):
        raise ValueError("Conflicting confirmed and excluded signals")
    if set(allowed) - set(PERMISSIONS):
        raise ValueError("Unknown permission")
    known_docs = {r["primary"] for r in routes.values()} | {p for r in routes.values() for p in r["related"]} | set(db["lookup_only"])
    if set(loaded) - known_docs:
        raise ValueError("Unknown loaded reference path")
    # User-confirmed / source-observed facets outrank free text. Never promote text
    # matches to confirmed intent, scope, permission, or a mandatory new dependency.
    suggestions = []
    for r in routes.values():
        if r["id"] in signals or r["id"] in exclude:
            continue
        hits = [a for a in r["aliases"] if matched(query.casefold(), a.casefold())]
        if hits:
            suggestions.append({"id": r["id"], "matches": hits,
                                "stage_fit": stage in r["stages"],
                                "permission_needed": r.get("permission") if r.get("permission") not in allowed else None})
    suggestions.sort(key=lambda x: (not x["stage_fit"], -max(map(len, x["matches"])), x["id"]))
    selected, deferred, blocked = [], [], []
    chosen = signals[:]
    # Fidelity is a declared intent, not a guessed reference asset.
    if intent == "fidelity" and "fidelity" not in exclude:
        chosen.append("fidelity")
    if broad:
        chosen.append(db["stage_defaults"][stage])
        if stage in ("design", "implement", "verify"):
            chosen.append("layout")
        if stage == "design":
            chosen.append("craft")
    for rid in unique(chosen):
        r = routes[rid]
        if rid in exclude:
            continue
        if r.get("permission") and r["permission"] not in allowed:
            blocked.append({"id": rid, "reason": "explicit or inherited authorization required", "permission": r["permission"]})
        elif stage not in r["stages"]:
            deferred.append({"id": rid, "reason": "different stage", "stages": r["stages"]})
        else:
            selected.append(r)
    # No matching task: explicitly request context instead of inventing a route.
    candidates = []
    for r in selected:
        candidates.append((r["primary"], r["id"], "confirmed task or broad-stage default"))
    if framework and stage == "implement":
        candidates.insert(1 if candidates else 0, ("knowledge/guides/" + db["frameworks"][framework] + ".md", "framework", "confirmed active framework"))
    # A related reference is discoverable, not automatically loaded. With one
    # selected route, use the first directly supporting guide only.
    if len(selected) == 1 and selected[0]["related"]:
        candidates.append((selected[0]["related"][0], selected[0]["id"], "direct support"))
    reads, pending, seen = [], [], set()
    for path, rid, reason in candidates:
        if path in seen:
            continue
        seen.add(path)
        item = {"path": path, "route": rid, "reason": reason}
        if path in loaded:
            continue
        if len(reads) < 3:
            reads.append(item)
        else:
            pending.append(item)
    # The hard acceptance contract lives in SKILL.md, independent of the reading budget.
    mandatory_ids = ["edge", "copy", "overlap", "audit"] if broad else []
    mandatory_ids += [r["id"] for r in selected if r.get("checks")]
    checks = unique(p for rid in unique(mandatory_ids) for p in routes[rid].get("checks", []))
    study_plan = None
    if craft_facets:
        if stage == "discover" or not mode:
            raise ValueError("confirmed study facets require actual mode and design/implement/verify stage")
        from search_design_studies import select
        study_plan = select(mode=mode, stage=stage, facets=craft_facets, query=query,
                            allow=allowed, media=study_media, gpu=study_gpu)
    return {"stage": stage, "intent": intent, "mode": mode, "framework": framework,
            "study_plan": study_plan,
            "status": "needs_context" if not selected and not reads else "plan_only",
            "read_now": reads, "pending_reads": pending, "already_read": loaded,
            "related_lookup": {r["id"]: r["related"] for r in selected},
            "mandatory_acceptance_candidates": checks,
            "deferred_routes": deferred, "blocked_routes": blocked,
            "unconfirmed_hints": suggestions,
            "requires_agent_review": True,
            "next": "Confirm hints against actual task/source. Read selected files; rerun at stage change or new evidence. Resolve applicable checks independently of budget; do not claim verification from this plan."}


def validate_catalog(db=None, root=ROOT):
    db = db if db is not None else load_catalog()
    errors = []
    ids = [r["id"] for r in db["routes"]]
    if len(ids) != len(set(ids)):
        errors.append("duplicate route ID")
    covered = set(db["lookup_only"])
    for r in db["routes"]:
        if not r["aliases"] or not r["stages"] or set(r["stages"]) - set(db["stages"]):
            errors.append("invalid aliases/stages: " + r["id"])
        if r.get("permission") and r["permission"] not in PERMISSIONS:
            errors.append("unknown permission: " + r["id"])
        covered.update([r["primary"], *r["related"], *r.get("checks", [])])
    covered.update("knowledge/guides/" + v + ".md" for v in db["frameworks"].values())
    for path in sorted(covered):
        if not (root / path).is_file():
            errors.append("missing path: " + path)
    actual = {p.relative_to(root).as_posix() for p in (root / "knowledge/guides").rglob("*.md")}
    for path in sorted(actual - covered):
        errors.append("unindexed reference: " + path)
    if set(db["stage_defaults"]) != set(db["stages"]) or set(db["stage_defaults"].values()) - set(ids):
        errors.append("invalid stage defaults")
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stage", choices=load_catalog()["stages"])
    p.add_argument("--intent", choices=INTENTS, default="fix")
    p.add_argument("--mode", choices=MODES)
    p.add_argument("--framework", choices=load_catalog()["frameworks"])
    p.add_argument("--signal", action="append", default=[])
    p.add_argument("--exclude", action="append", default=[])
    p.add_argument("--allow", action="append", choices=PERMISSIONS, default=[])
    p.add_argument("--loaded", action="append", default=[])
    p.add_argument("--query", default="")
    p.add_argument("--broad", action="store_true")
    p.add_argument("--craft-facet", action="append", default=[], help="Confirmed composition/interaction facet; see search_design_studies.py --list")
    p.add_argument("--study-media", action="append", default=[])
    p.add_argument("--study-gpu", action="store_true")
    p.add_argument("--list", action="store_true")
    p.add_argument("--lookup", help="Search specific reference titles or bilingual task aliases")
    p.add_argument("--validate", action="store_true")
    a = p.parse_args()
    if a.validate:
        errors = validate_catalog()
        print(json.dumps({"errors": errors}, ensure_ascii=False, indent=2))
        return int(bool(errors))
    if a.list:
        print(json.dumps([{"id": r["id"], "stages": r["stages"], "primary": r["primary"], "permission": r.get("permission")} for r in load_catalog()["routes"]], ensure_ascii=False, indent=2))
        return 0
    if a.lookup is not None:
        print(json.dumps(lookup(a.lookup, stage=a.stage), ensure_ascii=False, indent=2))
        return 0
    if not a.stage:
        p.error("--stage is required for routing")
    try:
        result = plan(stage=a.stage, intent=a.intent, mode=a.mode, framework=a.framework,
                      signals=a.signal, exclude=a.exclude, allowed=a.allow,
                      loaded=a.loaded, query=a.query, broad=a.broad,
                      craft_facets=a.craft_facet, study_media=a.study_media, study_gpu=a.study_gpu)
    except ValueError as e:
        p.error(str(e))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
