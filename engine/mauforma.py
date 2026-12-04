#!/usr/bin/env python3
"""Single knowledge/workflow CLI. JSON in/out; task records belong outside the Skill."""
import argparse
import json
import sys
from pathlib import Path
from graph import compile_graph, read, retrieve, find_resources, lookup_knowledge, ROOT
from workflow import task_search, replan, make_plan, initial_state, next_step, advance, rewind, mark_read, validate_catalogs

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("index")
    sub.add_parser("legacy-index")
    sub.add_parser("validate")
    n=sub.add_parser("node");n.add_argument("id")
    m=sub.add_parser("map");m.add_argument("domain")
    for cmd in ("resource","lookup"):
        resource=sub.add_parser(cmd);resource.add_argument("query");resource.add_argument("--framework");resource.add_argument("--mode");resource.add_argument("--allow",action="append",default=[]);resource.add_argument("--media",action="append",default=[]);resource.add_argument("--gpu",action="store_true")
    sec=sub.add_parser("sections");sec.add_argument("id")
    excerpt=sub.add_parser("excerpt");excerpt.add_argument("id");excerpt.add_argument("section")
    for cmd in ("search","plan"):
        pl=sub.add_parser(cmd);pl.add_argument("task",type=Path)
    st=sub.add_parser("init");st.add_argument("plan",type=Path)
    rp=sub.add_parser("replan");rp.add_argument("plan",type=Path);rp.add_argument("state",type=Path);rp.add_argument("task",type=Path)
    for cmd in ("next","complete","rewind","read"):
        s=sub.add_parser(cmd);s.add_argument("plan",type=Path);s.add_argument("state",type=Path)
        if cmd in {"complete","rewind"}:s.add_argument("step")
        if cmd=="complete":s.add_argument("evidence",type=Path)
        if cmd=="read":s.add_argument("ids",nargs="+")
    a=p.parse_args()
    try:
        graph=compile_graph(check_compatibility=a.cmd!="legacy-index")
        if a.cmd=="validate":
            validate_catalogs(graph);result={"nodes":len(graph["nodes"]),"relations":len(graph["relations"]),"status":"PASS","scope":"graph and workflow contracts only"}
        elif a.cmd=="index":result=graph
        elif a.cmd=="legacy-index":result=graph["legacy_projection"]
        elif a.cmd=="node":result={"node":graph["nodes"][a.id],"backlinks":graph["backlinks"][a.id]}
        elif a.cmd in {"resource","lookup"}:
            cfg=read(ROOT/"core/architecture.json")
            if set(a.allow)-set(cfg["permissions"]) or a.framework and a.framework not in cfg["frameworks"] or a.mode and a.mode not in cfg["modes"]:raise ValueError("Unknown resource constraint")
            finder=find_resources if a.cmd=="resource" else lookup_knowledge
            result=finder(graph,a.query,{"framework":a.framework,"mode":a.mode,"permissions":a.allow,"media":a.media,"gpu":a.gpu})
        elif a.cmd=="sections":result=graph["sections"][a.id]
        elif a.cmd=="excerpt":
            h=next((h for h in graph["sections"][a.id] if h["id"]==a.section),None)
            if not h:raise ValueError("Unknown section")
            lines=(ROOT/graph["nodes"][a.id]["path"]).read_text(encoding="utf-8").splitlines()
            print("\n".join(lines[h["start"]-1:h["end"]]))
            return 0
        elif a.cmd=="map":
            nodes=graph["nodes"]
            chosen=[n for n in nodes.values() if n["domain"]==a.domain]
            if not chosen:raise ValueError("Unknown domain")
            def label(key):
                n=nodes[key]
                return f"[{key}](../{n['path']})" if n.get("path") else f"[{key}](../knowledge/{n['domain']}/nodes.json)"
            print("# "+a.domain+" knowledge map\n")
            for n in sorted(chosen,key=lambda n:(n["type"],n["id"])):
                print("## "+n["title"]+"\n\n"+label(n["id"])+" · "+n["type"]+" · "+n["maturity"]+"\n")
                for relation,targets in n.get("relations",{}).items():
                    if targets:print("- "+relation+": "+", ".join(label(k) for k in targets))
                print()
            return 0
        elif a.cmd=="search":result=task_search(read(a.task),graph)
        elif a.cmd=="plan":result=make_plan(read(a.task),graph)
        else:
            plan=read(a.plan)
            # Rebuild canonical plan to reject edited dependencies or omitted obligations.
            if plan!=make_plan(plan["task"],graph):raise ValueError("Plan is stale or modified; rebuild from task")
            if a.cmd=="init":result=initial_state(plan)
            else:
                state=read(a.state)
                if a.cmd=="next":result=next_step(plan,state,graph)
                elif a.cmd=="complete":result=advance(plan,state,graph,a.step,read(a.evidence))
                elif a.cmd=="rewind":result=rewind(plan,state,a.step)
                elif a.cmd=="replan":result=replan(plan,state,read(a.task),graph)
                else:result=mark_read(plan,state,graph,a.ids)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print("ERROR: "+str(exc),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
