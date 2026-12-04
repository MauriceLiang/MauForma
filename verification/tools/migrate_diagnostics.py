#!/usr/bin/env python3
"""One-time checked relocation of runnable diagnostics. Run only on a clean worktree."""
import json
import re
import subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OLD="resources/data"
NEW="laboratory/diagnostics"

def tracked():
    return subprocess.check_output(["git","ls-files","-z"],cwd=ROOT).decode().split("\0")[:-1]

def main():
    if subprocess.check_output(["git","status","--porcelain"],cwd=ROOT).strip():raise SystemExit("Require a clean worktree")
    source=ROOT/OLD
    names=sorted([p.name for p in source.glob("*.html") if p.name!="preview.template.html"]+
                 [n for n in ("motion-continuity-lab.scenario.json","spacing-rhythm-lab-contract.json","icon-art-direction-lucide-license.txt") if (source/n).is_file()])
    if not names:raise SystemExit("No diagnostics to migrate")
    target=ROOT/NEW
    target.mkdir(parents=True,exist_ok=True)
    skip={"verification/tools/migrate_diagnostics.py","resources/layout-policy.json"}
    changed=[]
    for relative in tracked():
        p=ROOT/relative
        if relative in skip or relative.startswith("resources/vendor/") or p.suffix.lower() not in {".md",".json",".py",".mjs",".js",".html",".yml",".yaml",".css",".jsx",".tsx",".vue",".txt"}:continue
        old=p.read_text(encoding="utf-8");s=old
        for name in names:
            s=s.replace(OLD+"/"+name,NEW+"/"+name)
            # Quoted split path fragments in Python/JS.
            s=re.sub(r'(["\x27])resources/data\1\s*/\s*(["\x27])'+re.escape(name)+r'\2',lambda m:m[1]+NEW+"/"+name+m[1],s)
            s=re.sub(r'(["\x27])resources\1\s*/\s*(["\x27])data\2\s*/\s*(["\x27])'+re.escape(name)+r'\3',lambda m:m[1]+NEW+"/"+name+m[1],s)
            s=re.sub(r'(["\x27])resources/data\1\s*,\s*(["\x27])'+re.escape(name)+r'\2',lambda m:m[1]+NEW+"/"+name+m[1],s)
            s=re.sub(r'(["\x27])resources\1\s*,\s*(["\x27])data\2\s*,\s*(["\x27])'+re.escape(name)+r'\3',lambda m:m[1]+NEW+"/"+name+m[1],s)
        if relative=="verification/tools/generate_preview.py":
            s=s.replace('target = ASSETS / "preview.html"','target = ROOT / "'+NEW+'/preview.html"')
        if relative=="tests/test_laboratory_catalog.py":
            s=s.replace('(ROOT/"resources/data").glob("*.html")','(ROOT/"'+NEW+'").glob("*.html")')
            s=s.replace('        self.assertTrue(expected<={r["path"] for r in rows})','        self.assertTrue(expected<={r["path"] for r in rows})\n        self.assertEqual({p.name for p in (ROOT/"resources/data").glob("*.html")},{"preview.template.html"})\n        self.assertTrue(expected)')
        if relative=="verification/tools/validate_web_skill.py":
            s=s.replace("laboratory/examples|resources/data","laboratory/examples|laboratory/diagnostics|resources/data")
        if s!=old:
            p.write_text(s,encoding="utf-8");changed.append(relative)
    for name in names:
        p=source/name;q=target/name
        if q.exists():raise SystemExit("Target exists: "+str(q))
        p.rename(q)
    policy=json.loads((ROOT/"resources/layout-policy.json").read_text("utf-8"))
    policy["migration"]={"status":"MIGRATED","source":OLD,"target":NEW,"files":names,"exception":"preview.template.html is a reusable generation template, not a runnable diagnostic"}
    (ROOT/"resources/layout-policy.json").write_text(json.dumps(policy,indent=2)+"\n",encoding="utf-8")
    readme=ROOT/"resources/README.md"
    text=readme.read_text("utf-8").replace("for ownership and the pending diagnostic migration; do not copy or delete executable examples until all path consumers and relative imports migrate together.","for ownership. Runnable diagnostic HTML and associated scenario/license assets live in laboratory/diagnostics/; only the reusable preview generation template remains here.")
    readme.write_text(text,encoding="utf-8")
    (target/"README.md").write_text("# Diagnostic laboratory\n\nRunnable static diagnostic pages, scenarios and applicable licenses. Open from the repository HTTP server via the unified laboratory catalog. These are mechanism and regression examples, not independently certified production design. The generated preview is written here from the reusable resources/data/preview.template.html.\n",encoding="utf-8")
    # Maps are generated from graph metadata, not manually authored.
    import sys
    sys.path.insert(0,str(ROOT/"engine"))
    from graph import compile_graph
    from indexing import render_map
    graph=compile_graph()
    for domain in {n["domain"] for n in graph["nodes"].values()}:
        (ROOT/"maps"/(domain+".md")).write_text(render_map(graph,domain),encoding="utf-8")
    print(json.dumps({"moved":names,"updated":changed},indent=2))
if __name__=="__main__":main()
