"""Generated index bundles and knowledge audit candidates; no semantic auto-deletion."""
from __future__ import annotations
from collections import defaultdict
import json
import re
from itertools import combinations
from pathlib import Path
from graph import ROOT
from editorial import governance

def render_map(graph,domain):
    nodes=graph["nodes"]
    chosen=[n for n in nodes.values() if n["domain"]==domain]
    if not chosen:raise ValueError("Unknown domain")
    slug=lambda key:key.replace(".","-").replace("_","-").lower()
    def label(key):
        n=nodes[key]
        return f"[{key}](../{n['path']})" if n.get("path") else f"[{key}]({n['domain']}.md#"+slug(key)+")"
    lines=["# "+domain+" knowledge map","","Generated from canonical graph metadata; do not edit this index.",""]
    for n in sorted(chosen,key=lambda n:(n["type"],n["id"])):
        lines += ["## "+slug(n["id"]),"",n["id"]+" · "+n["title"]+" · "+n["type"]+" · "+n["maturity"],""]
        if n.get("path"):lines += ["Source: "+label(n["id"]),""]
        for relation,targets in n.get("relations",{}).items():
            if targets:lines.append("- "+relation+": "+", ".join(label(k) for k in targets))
        lines.append("")
    return "\n".join(lines)+"\n"

def bundle(graph,out):
    out=Path(out)
    if out.resolve().is_relative_to((ROOT/"knowledge").resolve()):raise ValueError("Generated indexes must not overwrite canonical knowledge")
    out.mkdir(parents=True,exist_ok=True)
    nodes=graph["nodes"]
    domains=defaultdict(list);search={}
    for key,n in sorted(nodes.items()):
        domains[n["domain"]].append(key)
        search[key]={"title":n["title"],"aliases":n.get("aliases",[]),"type":n["type"],"domain":n["domain"],"facets":n.get("facets",[]),"permission":n.get("permission"),"path":n.get("path"),"sections":[{"id":s["id"],"title":s["title"],"aliases":s.get("aliases",[])} for s in graph["sections"].get(key,[])]}
    parts={"nodes":nodes,"relations":graph["relations"],"backlinks":graph["backlinks"],"sections":graph["sections"],"search":search,"domains":dict(domains),"document-links":graph["document_links"]}
    parts["guide-topics"] = graph["guide_topics"]
    parts["search-facets"] = graph["search_facets"]
    parts["retrieval-concepts"]={"schema":1,"concepts":graph.get("retrieval_concepts", {})}
    for name,value in parts.items():
        (out/(name+".json")).write_text(json.dumps(value,sort_keys=True,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    manifest={"revision":graph["revision"],"files":[name+".json" for name in parts],"counts":{"nodes":len(nodes),"relations":len(graph["relations"]),"document_links":len(graph["document_links"]),"sections":sum(map(len,graph["sections"].values()))}}
    (out/"manifest.json").write_text(json.dumps(manifest,sort_keys=True,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return manifest

def audit(graph,root=ROOT):
    """Find exact normalized paragraph duplicates and weakly connected nodes.
    Similarity is not proof of semantic equivalence. No source is deleted.
    """
    paragraphs=defaultdict(list)
    for n in graph["nodes"].values():
        if n["type"]!="guide":continue
        lines=(root/n["path"]).read_text(encoding="utf-8").splitlines()
        buf=[];start=0;fence=None
        def finish():
            if not buf:return
            normalized=re.sub(r"\s+"," "," ".join(buf)).strip().casefold()
            if len(normalized)>=160:paragraphs[normalized].append({"id":n["id"],"path":n["path"],"start":start,"end":start+len(buf)-1})
        for i,line in enumerate(lines,1):
            mark=re.match(r"^\s{0,3}(`{3,}|~{3,})",line)
            if mark:
                finish();buf=[]
                if fence is None:fence=mark[1]
                elif mark[1][0]==fence[0] and len(mark[1])>=len(fence):fence=None
                continue
            if fence:continue
            if not line.strip() or line.startswith(("#","|","- ","* ",">")):
                finish();buf=[];continue
            if not buf:start=i
            buf.append(line)
        finish()
    duplicates=[{"sample":text[:240],"locations":items} for text,items in paragraphs.items() if len({r["id"] for r in items})>1]
    orphan=[key for key,n in graph["nodes"].items() if not any(n.get("relations",{}).values()) and not graph["backlinks"][key]]
    return {"scope":"mechanical duplicate/orphan candidates only; not semantic editorial review","guide_count":len(graph["sections"]),"duplicate_paragraphs":duplicates,"isolated_nodes":orphan,"editorial":near_duplicate_candidates(graph,root),"governance":governance(graph,root)}

def near_duplicate_candidates(graph,root=ROOT,limit=60):
    """Bounded, bilingual lexical candidate ranking; never delete on similarity."""
    records=[]; long_sections=[]
    for key,n in sorted(graph["nodes"].items()):
        if n["type"]!="guide":continue
        lines=(root/n["path"]).read_text(encoding="utf-8").splitlines()
        for h in graph["sections"].get(key,[]):
            # Audit direct section text, not repeated descendant bodies.
            end=h["direct_end"]
            text=" ".join(lines[h["start"]:end])
            if len(text)>4500:long_sections.append({"id":key,"section":h["id"],"title":h["title"],"characters":len(text)})
        fence=None
        for i,line in enumerate(lines,1):
            mark=re.match(r"^\s{0,3}(`{3,}|~{3,})",line)
            if mark:
                if fence is None:fence=mark[1]
                elif mark[1][0]==fence[0] and len(mark[1])>=len(fence):fence=None
                continue
            if fence or len(line.strip())<100 or line.startswith(("#","|","<")):continue
            normalized=re.sub(r"[^\w\s]"," ",line.casefold())
            words=re.findall(r"[a-z][a-z0-9]+",normalized)
            han=re.findall(r"[\u3400-\u9fff]+",normalized)
            features=set(words)|{w[j:j+2] for w in han for j in range(len(w)-1)}
            if len(features)<12:continue
            records.append((key,i,line.strip(),features))
    postings=defaultdict(list)
    for i,(_,_,_,features) in enumerate(records):
        for term in features:postings[term].append(i)
    pairs=defaultdict(int)
    for group in postings.values():
        # Common boilerplate cannot create quadratic candidate explosions.
        if len(group)>100:continue
        for a,b in combinations(group,2):
            if records[a][0]!=records[b][0]:pairs[a,b]+=1
    results=[]
    for (a,b),shared in pairs.items():
        if shared<8:continue
        x,y=records[a],records[b]
        score=len(x[3]&y[3])/len(x[3]|y[3])
        if score<0.48 or x[2].casefold()==y[2].casefold():continue
        results.append({"score":round(score,3),"locations":[{"id":r[0],"line":r[1],"sample":r[2][:240]} for r in (x,y)],"decision":"REVIEW_REQUIRED"})
    return {"scope":"lexical near-duplicate candidates, not semantic equivalence","candidate_count":len(results),"candidates":sorted(results,key=lambda r:(-r["score"],str(r["locations"])))[:limit],"long_sections":sorted(long_sections,key=lambda r:-r["characters"])}
