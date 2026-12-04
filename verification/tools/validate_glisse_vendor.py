#!/usr/bin/env python3
"""Verify pinned Glisse source provenance, recorded local patches, and inventory."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def validate(root=ROOT):
    base=root/"resources/vendor/glisse"
    db=json.loads((base/"UPSTREAM.json").read_text("utf-8"))
    errors=[]
    if db.get("repository")!="0kzh/glisse" or db.get("commit")!="91ea5e93786588b57c952ba28add1a4192caecc0" or db.get("license")!="MIT":
        errors.append("Unexpected upstream identity")
    patches={}
    for patch in db.get("localPatches", []):
        path=patch.get("path")
        if not path or path in patches:
            errors.append("Missing or duplicate local patch path "+str(path));continue
        patches[path]=patch
    expected=set()
    for row in db["files"]:
        p=base/row["path"]
        if not p.resolve().is_relative_to(base.resolve()) or not p.is_file():
            errors.append("Missing source "+row["path"]);continue
        expected.add(row["path"])
        data=p.read_bytes()
        digest=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
        if digest==row["sha"] and len(data)==row["size"]:
            continue
        patch=patches.get(row["path"])
        if not patch:
            errors.append("Source differs from pinned revision without a recorded local patch "+row["path"])
            continue
        if patch.get("upstreamSha")!=row["sha"]:
            errors.append("Local patch does not identify the pinned upstream blob "+row["path"])
        if digest!=patch.get("sha") or len(data)!=patch.get("size") or not patch.get("reason"):
            errors.append("Source differs from its recorded local patch "+row["path"])
    for path in patches:
        if path not in expected:
            errors.append("Local patch is outside the pinned source inventory "+path)
    actual={p.relative_to(base).as_posix() for p in (base/"src").rglob("*") if p.is_file()}
    if actual!={p for p in expected if p.startswith("src/")}:
        errors.append("Unexpected component source inventory")
    if "Copyright (c) 2026 Kelvin Zhang" not in (base/"LICENSE").read_text("utf-8"):
        errors.append("Missing upstream copyright")
    if len(expected)!=53:
        errors.append("Incomplete pinned inventory")
    return errors
if __name__=="__main__":
    errors=validate()
    print(json.dumps({"errors":errors,"scope":"source provenance only; not optical or aesthetic certification"},indent=2))
    raise SystemExit(bool(errors))
