"""On-demand section-level retrieval; no permission or rule inference."""
import re
from graph import ROOT, lexical_score, incompatibilities, normalized

def search_sections(graph,query,task,root=ROOT,limit=12):
    if not query.strip():raise ValueError("Query required")
    hits=[]
    for key,sections in graph["sections"].items():
        node=graph["nodes"][key]
        if not sections:continue
        lines=(root/node["path"]).read_text(encoding="utf-8").splitlines()
        reasons=incompatibilities(node,task)
        for section in sections:
            end=min([h["start"]-1 for h in sections if section["start"]<h["start"]<=section["end"]]+[section["end"]])
            text=" ".join(lines[section["start"]:end])
            heading=lexical_score(query,section["title"])
            # Rank bounded paragraph/line excerpts, not the entire document.
            candidates=[(i,lexical_score(query,line)) for i,line in enumerate(lines[section["start"]:end],section["start"]+1) if line.strip()]
            best=max(candidates,key=lambda p:p[1],default=(section["start"],0))
            score=max(heading,best[1]//2)
            if not score:continue
            sample=lines[best[0]-1].strip()[:280]
            hits.append({"id":key,"section":section["id"],"title":section["title"],"path":node["path"],"start":section["start"],"end":end,"score":score,"matched_line":best[0],"sample":sample,"compatible":not reasons,"blocked_reasons":reasons,"selection_required":True})
    return sorted(hits,key=lambda x:(not x["compatible"],-x["score"],x["id"],x["start"]))[:limit]
