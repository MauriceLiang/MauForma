#!/usr/bin/env python3
"""Single knowledge/workflow CLI. JSON in/out; task records belong outside the Skill."""
import argparse
import json
import sys
from pathlib import Path
from graph import compile_graph, read, retrieve, find_resources, lookup_knowledge, ROOT
from indexing import bundle, audit, render_map
from section_search import search_sections
from sections import find_section, section_text
from editorial import governance
from workflow import task_search, replan, make_plan, initial_state, next_step, advance, rewind, mark_read, validate_catalogs, workflow_revision

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("index")
    sub.add_parser("legacy-index")
    sub.add_parser("audit-knowledge")
    build=sub.add_parser("build-index");build.add_argument("out",type=Path)
    sub.add_parser("validate")
    n=sub.add_parser("node");n.add_argument("id")
    m=sub.add_parser("map");m.add_argument("domain")
    for cmd in ("resource","lookup","search-sections"):
        resource=sub.add_parser(cmd);resource.add_argument("query");resource.add_argument("--framework");resource.add_argument("--mode");resource.add_argument("--allow",action="append",default=[]);resource.add_argument("--media",action="append",default=[]);resource.add_argument("--gpu",action="store_true")
    sec=sub.add_parser("sections");sec.add_argument("id")
    excerpt=sub.add_parser("excerpt");excerpt.add_argument("id");excerpt.add_argument("section")
    excerpt.add_argument("--direct", action="store_true", help="show the section's own text without subheadings")
    for cmd in ("search","plan"):
        pl=sub.add_parser(cmd);pl.add_argument("task",type=Path)
    st=sub.add_parser("init");st.add_argument("plan",type=Path)
    rp=sub.add_parser("replan");rp.add_argument("plan",type=Path);rp.add_argument("state",type=Path);rp.add_argument("task",type=Path)
    for cmd in ("next","complete","rewind","read"):
        s=sub.add_parser(cmd);s.add_argument("plan",type=Path);s.add_argument("state",type=Path)
        if cmd in {"complete","rewind"}:s.add_argument("step")
        if cmd=="complete":s.add_argument("evidence",type=Path)
        if cmd=="read":
            s.add_argument("ids",nargs="+")
            s.add_argument("--section",action="append",default=[],help="record an inspected required section of a single guide")
        if cmd in {"next","read"}:s.add_argument("--step",dest="ready_step")
    a=p.parse_args()
    try:
        graph=compile_graph(check_compatibility=a.cmd!="legacy-index")
        if a.cmd=="validate":
            validate_catalogs(graph)
            governance(graph)
            for domain in {n["domain"] for n in graph["nodes"].values()}:
                if (ROOT/"maps"/(domain+".md")).read_text(encoding="utf-8")!=render_map(graph,domain):raise ValueError("Stale generated domain map: "+domain)
            result={"nodes":len(graph["nodes"]),"relations":len(graph["relations"]),"status":"PASS","scope":"graph and workflow contracts only"}
        elif a.cmd=="index":result=graph
        elif a.cmd=="legacy-index":result=graph["legacy_projection"]
        elif a.cmd=="build-index":result=bundle(graph,a.out)
        elif a.cmd=="audit-knowledge":result=audit(graph)
        elif a.cmd=="node":result={"node":graph["nodes"][a.id],"backlinks":graph["backlinks"][a.id]}
        elif a.cmd in {"resource","lookup","search-sections"}:
            cfg=read(ROOT/"core/architecture.json")
            if set(a.allow)-set(cfg["permissions"]) or a.framework and a.framework not in cfg["frameworks"] or a.mode and a.mode not in cfg["modes"]:raise ValueError("Unknown resource constraint")
            finder={"resource":find_resources,"lookup":lookup_knowledge,"search-sections":search_sections}[a.cmd]
            result=finder(graph,a.query,{"framework":a.framework,"mode":a.mode,"permissions":a.allow,"media":a.media,"gpu":a.gpu})
        elif a.cmd=="sections":result=graph["sections"][a.id]
        elif a.cmd=="excerpt":
            h=find_section(graph,a.id,a.section)
            lines=(ROOT/graph["nodes"][a.id]["path"]).read_text(encoding="utf-8").splitlines()
            print(section_text(lines,h,direct=a.direct),end="")
            return 0
        elif a.cmd=="map":
            print(render_map(graph,a.domain),end="")
            return 0
        elif a.cmd=="search":result=task_search(read(a.task),graph)
        elif a.cmd=="plan":result=make_plan(read(a.task),graph)
        else:
            plan=read(a.plan)
            # Rebuild canonical plan to reject edited dependencies or omitted obligations.
            if a.cmd=="replan" and (plan.get("graph_revision")!=graph["revision"] or plan.get("workflow_revision")!=workflow_revision()):
                from workflow import digest
                if plan.get("plan_id")!=digest({k:v for k,v in plan.items() if k!="plan_id"}):raise ValueError("Modified old plan")
            elif plan!=make_plan(plan["task"],graph):raise ValueError("Plan is stale or modified; rebuild from task")
            if a.cmd=="init":result=initial_state(plan)
            else:
                state=read(a.state)
                if a.cmd=="next":result=next_step(plan,state,graph,a.ready_step)
                elif a.cmd=="complete":result=advance(plan,state,graph,a.step,read(a.evidence))
                elif a.cmd=="rewind":result=rewind(plan,state,a.step)
                elif a.cmd=="replan":result=replan(plan,state,read(a.task),graph)
                else:result=mark_read(plan,state,graph,a.ids,a.ready_step,a.section)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print("ERROR: "+str(exc),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
