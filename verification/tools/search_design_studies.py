#!/usr/bin/env python3
"""Local authored design references. Confirmed facets select; text only hints."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "resources/data/design-study-catalog.json"
MODES = ("Operate","Read","Persuade","Experience")
STAGES = ("design","implement","verify")
PERMISSIONS = ("expressive-motion","creative-scene","optics")
LEVELS = ("technique-study","design-study","product-reference")

def load():
    return json.loads(CATALOG.read_text("utf-8"))

def match(q, word):
    w = word.casefold()
    return bool(re.search(r"(?<![a-z0-9])"+re.escape(w)+r"(?![a-z0-9])", q)) if w.isascii() else w in q

def select(*, mode, stage, facets=(), query="", allow=(), media=(), gpu=False,
           limit=3, catalog=None):
    db = catalog if catalog is not None else load()
    if mode not in MODES or stage not in STAGES or not 1 <= limit <= 3:
        raise ValueError("invalid mode, stage or limit")
    if set(facets)-set(db["facets"]) or set(allow)-set(PERMISSIONS):
        raise ValueError("unknown confirmed facet or permission")
    q = query.casefold()
    eligible, blocked, hints = [], [], []
    for row in db["studies"]:
        hits = sorted(set(facets)&set(row["facets"]))
        words = [a for a in row["aliases"] if match(q,a)]
        if not hits and not words:
            continue
        if mode not in row["modes"] or stage not in row["stages"]:
            continue
        missing = []
        if row["permission"] and row["permission"] not in allow:
            missing.append("authorization: "+row["permission"])
        if row["requiresGpu"] and not gpu:
            missing.append("GPU not confirmed")
        if not set(row["requiresMedia"]) <= set(media):
            missing.append("required media not confirmed")
        if row["availability"] != "local":
            missing.append("source unavailable")
        if missing:
            blocked.append({"id":row["id"],"reasons":missing})
            continue
        if not hits:
            hints.append({"id":row["id"],"facets":row["facets"],"queryMatches":words})
            continue
        eligible.append({**row,"confirmedMatches":hits,"queryMatches":words})
    eligible.sort(key=lambda r:(-len(r["confirmedMatches"]),-LEVELS.index(r["level"]),
                                 -len(r["queryMatches"]),r["id"]))
    return {"status":"plan-only" if eligible else "needs-confirmed-fit",
            "primary":eligible[0] if eligible else None,"supporting":eligible[1:limit],
            "blocked":blocked,"unconfirmedHints":hints,
            "note":"Confirm task, contraindications and actual source/render. No aesthetic certification or new scope authorization."}

def validate(db=None, root=ROOT):
    db = db if db is not None else load()
    errors, ids = [], set()
    if db.get("schema") != 1: errors.append("unknown schema")
    for r in db["studies"]:
        id = r["id"]
        if id in ids: errors.append("duplicate "+id)
        ids.add(id)
        if not r["facets"] or set(r["facets"])-set(db["facets"]): errors.append("invalid facets "+id)
        if not r["modes"] or set(r["modes"])-set(MODES) or not r["stages"] or set(r["stages"])-set(STAGES): errors.append("invalid mode/stage "+id)
        if r["permission"] not in (None,*PERMISSIONS): errors.append("invalid permission "+id)
        if r["requiresGpu"] and r["permission"]!="creative-scene": errors.append("GPU permission missing "+id)
        if r["level"] not in LEVELS or r["availability"]!="local": errors.append("invalid level/availability "+id)
        for k in ("task","contentShape","composition","contraindications","framework","aliases","license","provenance","verification"):
            if not r.get(k): errors.append("missing "+k+" "+id)
        if r["level"]=="product-reference" and r["verification"]!="independent-review": errors.append("unsupported product reference "+id)
        for p in r["paths"]:
            candidate = (root/p).resolve()
            if not candidate.is_relative_to(root.resolve()) or not candidate.is_file(): errors.append("invalid path "+p)
        if not r["paths"]: errors.append("missing sources "+id)
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--validate",action="store_true")
    p.add_argument("--list",action="store_true")
    p.add_argument("--mode",choices=MODES)
    p.add_argument("--stage",choices=STAGES,default="design")
    p.add_argument("--facet",action="append",default=[])
    p.add_argument("--query",default="")
    p.add_argument("--allow",action="append",choices=PERMISSIONS,default=[])
    p.add_argument("--media",action="append",default=[])
    p.add_argument("--gpu",action="store_true")
    a=p.parse_args()
    if a.validate:
        errors=validate()
        print(json.dumps({"errors":errors},indent=2))
        return int(bool(errors))
    if a.list:
        print(json.dumps({"facets":load()["facets"],"studies":[{"id":r["id"],"level":r["level"],"modes":r["modes"]} for r in load()["studies"]]},ensure_ascii=False,indent=2))
        return 0
    if not a.mode:p.error("--mode required")
    try: print(json.dumps(select(mode=a.mode,stage=a.stage,facets=a.facet,query=a.query,allow=a.allow,media=a.media,gpu=a.gpu),ensure_ascii=False,indent=2))
    except ValueError as e:p.error(str(e))
    return 0
if __name__=="__main__": raise SystemExit(main())
