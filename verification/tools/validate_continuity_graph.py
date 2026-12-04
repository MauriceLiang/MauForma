#!/usr/bin/env python3
"""Validate declared route identity and transition contracts, not visual quality."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

RELATIONS = {
    "persistent": {"preserve", "indicator-travel", "theme-paint", "instant"},
    "same-object": {"shared-element", "container-transform", "layout-morph", "position-only", "camera", "instant"},
    "related-context": {"handoff", "local-crossfade", "instant"},
    "departing": {"local-exit", "mask", "instant"},
    "arriving": {"local-enter", "mask", "instant"},
    "unrelated": {"local-crossfade", "directional", "instant"},
}
AUTHORITY = {"confirmed", "delegated", "inherited", "unresolved"}
MOTION = {"none", "restrained", "expressive"}

def useful(value):
    return isinstance(value, str) and len(value.strip()) >= 3

def validate(graph):
    errors = []
    if not isinstance(graph, dict) or graph.get("schema") != 1:
        return ["invalid graph schema"]
    if not useful(graph.get("productScope")):
        errors.append("missing actual product scope")
    policy = graph.get("motionPolicy")
    if not isinstance(policy, dict):
        policy = {}
    if policy.get("authority") not in AUTHORITY or policy.get("intensity") not in MOTION or not useful(policy.get("evidence")):
        errors.append("missing motion authority/intensity/evidence")
    states = graph.get("states")
    if not isinstance(states, list) or len(states) < 2:
        return errors + ["at least two concrete states required"]
    state_map = {}
    for state in states:
        if not isinstance(state, dict) or not useful(state.get("id")) or state.get("id") in state_map:
            errors.append("invalid/duplicate state"); continue
        sid = state["id"]
        state_map[sid] = {}
        if not useful(state.get("route")) or not useful(state.get("source")):
            errors.append(sid + ": missing route/source")
        nodes = state.get("nodes")
        if not isinstance(nodes, list) or not nodes:
            errors.append(sid + ": missing node inventory"); continue
        identities, selectors = set(), set()
        for n in nodes:
            if not isinstance(n, dict) or not all(useful(n.get(k)) for k in ("id", "selector", "identity", "scope", "role", "coordinateSpace")):
                errors.append(sid + ": invalid node"); continue
            identity = (n["identity"], n["scope"], n["role"])
            if n["id"] in state_map[sid] or identity in identities or n["selector"] in selectors:
                errors.append(sid + ": duplicate endpoint identity/selector " + n["id"])
            identities.add(identity); selectors.add(n["selector"]); state_map[sid][n["id"]] = n
    edges = graph.get("transitions")
    if not isinstance(edges, list) or not edges:
        return errors + ["missing actual transitions"]
    pairs = set()
    one_way = set()
    for e in edges:
        if not isinstance(e, dict):
            errors.append("invalid transition"); continue
        a,b = e.get("from"),e.get("to")
        if a not in state_map or b not in state_map or a == b:
            errors.append("unknown/equal transition endpoints"); continue
        label = a + " -> " + b
        if (a,b) in pairs: errors.append(label + ": duplicate transition")
        pairs.add((a,b))
        if useful(e.get('reverseNotApplicableReason')):
            one_way.add((a,b))
        for k in ("trigger","stateCommit","interrupt","fallback","reducedMotion","historyFocusScroll","evidence"):
            if not useful(e.get(k)): errors.append(label + ": missing " + k)
        if e.get("latestIntentWins") is not True: errors.append(label + ": latest intent must win")
        if e.get("blocksNavigation") is not False: errors.append(label + ": animation must not gate navigation")
        if e.get("expressive") is not False and e.get("expressive") is not True:
            errors.append(label + ": explicit expressive flag required")
        if e.get("expressive") is True and (policy.get("authority") not in {"confirmed","inherited","delegated"} or policy.get("intensity") != "expressive"):
            errors.append(label + ": expressive motion not authorized")
        links=e.get("links")
        if not isinstance(links,list) or not links:
            errors.append(label + ": missing relationship map"); continue
        seen_a,seen_b=set(),set()
        for link in links:
            if not isinstance(link,dict):
                errors.append(label + ": malformed relationship"); continue
            rel=link.get("relation"); treatment=link.get("treatment")
            if rel not in RELATIONS or treatment not in RELATIONS[rel]:
                errors.append(label + ": incompatible relation/treatment"); continue
            if not useful(link.get("reason")): errors.append(label + ": missing relationship reason")
            if (policy.get("authority") == "unresolved" or policy.get("intensity") == "none") and treatment not in {"preserve","instant"}:
                errors.append(label + ": motion choice unresolved or disabled")
            x,y=link.get("source"),link.get("target")
            na,nb=state_map[a].get(x),state_map[b].get(y)
            expected_a=rel!="arriving"; expected_b=rel!="departing"
            if (expected_a and na is None) or (not expected_a and x is not None) or (expected_b and nb is None) or (not expected_b and y is not None):
                errors.append(label + ": missing or unexpected relationship endpoint"); continue
            if x is not None:
                if x in seen_a: errors.append(label + ": source mapped twice "+x)
                seen_a.add(x)
            if y is not None:
                if y in seen_b: errors.append(label + ": target mapped twice "+y)
                seen_b.add(y)
            if rel in {"same-object","persistent"} and na and nb:
                if any(na[k]!=nb[k] for k in ("identity","scope","role","coordinateSpace")):
                    errors.append(label + ": false shared identity "+x+" / "+y)
            if rel=="persistent" and treatment=="preserve" and na and nb and na["selector"]!=nb["selector"]:
                errors.append(label + ": preserved shell must identify same node")
        if seen_a != set(state_map[a]) or seen_b != set(state_map[b]):
            errors.append(label + ": unmapped declared endpoints")
    for a,b in pairs:
        if (b,a) not in pairs and (a,b) not in one_way:
            errors.append(a+" -> "+b+": reverse transition missing")
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("graph",type=Path)
    a=p.parse_args()
    try:
        errors=validate(json.loads(a.graph.read_text(encoding="utf-8")))
    except (OSError,ValueError,TypeError,KeyError) as e:
        errors=["invalid input: "+str(e)]
    print(json.dumps({"status":"INVALID" if errors else "CONTRACT_COMPLETE_NOT_VISUALLY_VERIFIED","errors":errors},ensure_ascii=False,indent=2))
    return int(bool(errors))

if __name__=="__main__":
    raise SystemExit(main())
