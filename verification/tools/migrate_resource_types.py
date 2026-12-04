#!/usr/bin/env python3
"""One-time resource classification, validated on a clean worktree."""
import json
import re
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE="resources/data"
def main():
    if subprocess.check_output(["git","status","--porcelain"],cwd=ROOT).strip():raise SystemExit("Require clean worktree")
    data=ROOT/SOURCE
    destinations={}
    for p in sorted(data.iterdir()):
        if p.name.endswith(".schema.json"):dest="resources/schemas"
        elif p.suffix==".css":dest="resources/styles"
        elif p.name=="preview.template.html":dest="resources/templates"
        elif p.suffix in {".md",".txt"}:dest="resources/references"
        elif p.name.endswith(".example.json"):dest="laboratory/fixtures"
        else:continue
        destinations[p.name]=dest
    if not destinations:raise SystemExit("No resources to classify")
    skip={"verification/tools/migrate_resource_types.py","verification/tools/migrate_diagnostics.py","resources/layout-policy.json"}
    tracked=subprocess.check_output(["git","ls-files","-z"],cwd=ROOT).decode().split("\0")[:-1]
    changed=[]
    for rel in tracked:
        p=ROOT/rel
        if rel in skip or rel.startswith("resources/vendor/") or rel.startswith(".github/workflows/diagnostic-migration-once") or p.suffix not in {".md",".json",".py",".mjs",".js",".html",".yml",".yaml",".css",".tsx",".jsx",".vue",".txt"}:continue
        old=p.read_text("utf-8");s=old
        for name,dest in destinations.items():
            s=s.replace(SOURCE+"/"+name,dest+"/"+name)
            for separator in (r'\s*/\s*',r'\s*,\s*'):
                s=re.sub(r'(["\x27])resources/data\1'+separator+r'(["\x27])'+re.escape(name)+r'\2',lambda m:m[1]+dest+"/"+name+m[1],s)
                s=re.sub(r'(["\x27])resources\1'+separator+r'(["\x27])data\2'+separator+r'(["\x27])'+re.escape(name)+r'\3',lambda m:m[1]+dest+"/"+name+m[1],s)
        if rel=="verification/tools/generate_preview.py":
            s=s.replace('ASSETS = ROOT / "resources/data"','STYLES = ROOT / "resources/styles"')
            s=s.replace('(ASSETS / "preview.template.html")','(ROOT / "resources/templates/preview.template.html")').replace('(ASSETS / filename)','(STYLES / filename)')
        if rel=="verification/tools/validate_design_system.py":
            s=s.replace('(ASSETS / "themes.css")','(ROOT / "resources/styles/themes.css")')
        if rel=="tests/test_laboratory_catalog.py":
            s=s.replace('self.assertEqual({p.name for p in (ROOT/"resources/data").glob("*.html")},{"preview.template.html"})','self.assertFalse(list((ROOT/"resources/data").glob("*.html")))\n        self.assertTrue((ROOT/"resources/templates/preview.template.html").is_file())')
        if rel in {"verification/tools/validate_web_skill.py","verification/tools/validate_semantic_boundaries.py"}:
            s=s.replace("resources/data|","resources/data|resources/schemas|resources/styles|resources/templates|resources/references|laboratory/fixtures|")
            if rel.endswith("validate_semantic_boundaries.py"):
                s=s.replace('"resources/data/", "SKILL.md"','"resources/data/", "resources/schemas/", "resources/styles/", "resources/templates/", "resources/references/", "laboratory/fixtures/", "SKILL.md"')
        if rel=="resources/README.md":
            s=s.replace("only the reusable preview generation template remains here.","styles, schemas, generation templates, reference provenance and fixtures each have a dedicated directory.")
        if s!=old:p.write_text(s,encoding="utf-8");changed.append(rel)
    for name,dest in destinations.items():
        target=ROOT/dest;target.mkdir(parents=True,exist_ok=True)
        if (target/name).exists():raise SystemExit("Destination already exists")
        (data/name).rename(target/name)
    policy=ROOT/"resources/layout-policy.json";record=json.loads(policy.read_text("utf-8"))
    record["ownership"][0]["role"]="machine-readable catalogs, reusable decision data and compatibility contracts"
    for path,role in [("resources/schemas","machine-readable schema definitions"),("resources/styles","reusable CSS tokens and component/theme styles"),("resources/templates","generation-only source templates"),("resources/references","provenance documents and licenses"),("laboratory/fixtures","non-production example input records")]:
        if not any(item["path"]==path for item in record["ownership"]):
            record["ownership"].append({"path":path,"role":role})
    record["migration"]["exception"]="No runnable HTML or generation template remains in resources/data"
    record.setdefault("typed_resources",{}).update({name:dest+"/"+name for name,dest in destinations.items()})
    policy.write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
    sys.path.insert(0,str(ROOT/"engine"))
    from graph import compile_graph
    from indexing import render_map
    graph=compile_graph()
    for domain in {n["domain"] for n in graph["nodes"].values()}:
        (ROOT/"maps"/(domain+".md")).write_text(render_map(graph,domain),encoding="utf-8")
    print(json.dumps({"moved":destinations,"updated":changed},indent=2))
if __name__=="__main__":main()
