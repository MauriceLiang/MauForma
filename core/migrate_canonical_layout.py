"""One-time physical layout migration, scoped to a clean feature checkout.
No network, no source edits inside the pinned third-party inventory.
"""
from pathlib import Path
import os
import posixpath
import re
import json
import subprocess
import shutil

ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
ROOTS={"references":"knowledge/guides","assets":"resources/data","examples":"laboratory/examples","scripts":"verification/tools","vendor":"resources/vendor"}
TEMP={"core/migrate_canonical_layout.py",".github/workflows/canonical-layout-migration.yml"}
paths=subprocess.check_output(["git","ls-files","-z"]).decode().split("\0")
paths=[p for p in paths if p and p not in TEMP]
known={""}
for p in paths:
    known.add(p)
    known.update(x.as_posix() for x in Path(p).parents if x.as_posix()!=".")
def mapped(p):
    root,sep,tail=p.partition("/")
    return ROOTS.get(root,root)+(sep+tail if sep else "")
def normalize(p):
    result=posixpath.normpath(p)
    return "" if result=="." else result
def exists(p):
    return p.rstrip("/") in known
prefix="|".join(ROOTS)
token=re.compile(r"(?:\.\./|\./)+(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]*|(?<![A-Za-z0-9_./-])(?:"+prefix+r")/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]*")
abs_path=re.compile(r"/("+prefix+r")/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]*")
extensions={".md",".json",".py",".mjs",".js",".jsx",".ts",".tsx",".vue",".html",".css",".yml",".yaml",".txt",".svg",".sh"}
def rewrite(text,old,new):
    old_dir=posixpath.dirname(old);new_dir=posixpath.dirname(new)
    def path_match(m):
        value=m.group()
        if value.startswith("."):
            absolute=normalize(posixpath.join(old_dir,value))
            if absolute in known:
                target=posixpath.relpath(mapped(absolute) or ".",new_dir or ".")
                if value.endswith("/") and not target.endswith("/"):target+="/"
                if value.startswith("./") and not target.startswith("."):target="./"+target
                return target
            return value
        return mapped(value)
    text=token.sub(path_match,text)
    text=re.sub(r"(github\.com/MauriceLiang/MauForma/(?:blob|tree)/[^/]+/)("+prefix+r")(?=/)",lambda m:m[1]+ROOTS[m[2]],text)
    def absolute_match(m):
        value=m.group(); before=text[m.start()-1:m.start()]
        if before and re.match(r"[A-Za-z0-9_./-]",before):return value
        return "/"+mapped(value[1:]) if exists(value[1:]) else value
    text=abs_path.sub(absolute_match,text)
    if Path(old).suffix in {".py",".mjs",".js",".jsx",".ts",".tsx"}:
        text=re.sub(r"""(["'])(references|assets|examples|scripts|vendor)\1""",lambda m:m[1]+ROOTS[m[2]]+m[1],text)
        text=re.sub(r"references\|examples\|assets\|scripts|references\|scripts\|assets\|examples","knowledge/guides|laboratory/examples|resources/data|verification/tools",text)
        if old.startswith("scripts/"):
            text=re.sub(r"(__file__\s*\)\.resolve\(\)\.parents)\[1\]",r"\g<1>[2]",text)
            text=re.sub(r"(Path\(__file__\)\.resolve\(\)\.parent)\.parent\b",r"\1.parent.parent",text)
            text=re.sub(r"""(path\.resolve\(\s*(?:__dirname|dirname)\s*,\s*["'])\.\.(["'])""",r"\1../..\2",text)
    if old==".gitignore":
        text=re.sub(r"^/("+prefix+r")/",lambda m:"/"+ROOTS[m[1]]+"/",text,flags=re.M)
    return text

assert all((ROOT/p).exists() for p in ROOTS)
assert not any((ROOT/p).exists() for p in ROOTS.values())
rewritten=0;moved=0
# Read first, then move; do not transform any vendor blob.
for old in paths:
    p=ROOT/old
    new=mapped(old)
    if p.is_symlink():raise RuntimeError("Unexpected symlink: "+old)
    if not old.startswith(("vendor/",".github/workflows/")) and (p.suffix in extensions or old==".gitignore"):
        raw=p.read_bytes()
        s=raw.decode("utf-8")
        updated=rewrite(s,old,new)
        if updated!=s:
            p.write_bytes(updated.encode("utf-8"));rewritten+=1
    if old!=new:moved+=1
for old,new in ROOTS.items():
    target=ROOT/new
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.move(str(ROOT/old),str(target))
(ROOT/"core/layout.json").write_text(json.dumps({"schema":1,"previous":ROOTS,"canonical":{"knowledge":"knowledge/guides","resources":"resources/data","examples":"laboratory/examples","vendor":"resources/vendor","tools":"verification/tools"},"note":"Stable knowledge IDs remain unchanged; former root paths are not runtime dependencies."},indent=2)+"\n")
# Workflow definitions are updated separately with the normal repository connector.
# Keep the one-time helper until the branch migration commit is verified.
print(json.dumps({"moved":moved,"rewritten":rewritten,"vendor_blobs_preserved":len([p for p in paths if p.startswith("vendor/")]),"old_roots_remaining":[p for p in ROOTS if (ROOT/p).exists()]}))
