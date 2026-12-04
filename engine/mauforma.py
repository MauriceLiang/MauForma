#!/usr/bin/env python3
"""Single knowledge/workflow CLI. JSON in/out; task records belong outside the Skill."""
import argparse
import json
import sys
from pathlib import Path
from graph import compile_graph, read, retrieve
from workflow import normalize, make_plan, initial_state, next_step, advance, rewind, mark_read, validate_catalogs

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("index")
    sub.add_parser("validate")
    n=sub.add_parser("node");n.add_argument("id")
    for cmd in ("search","plan"):
        pl=sub.add_parser(cmd);pl.add_argument("task",type=Path)
    st=sub.add_parser("init");st.add_argument("plan",type=Path)
    for cmd in ("next","complete","rewind","read"):
        s=sub.add_parser(cmd);s.add_argument("plan",type=Path);s.add_argument("state",type=Path)
        if cmd in {"complete","rewind"}:s.add_argument("step")
        if cmd=="complete":s.add_argument("evidence",type=Path)
        if cmd=="read":s.add_argument("ids",nargs="+")
    a=p.parse_args()
    try:
        graph=compile_graph()
        if a.cmd=="validate":
            validate_catalogs(graph);result={"nodes":len(graph["nodes"]),"relations":len(graph["relations"]),"status":"PASS","scope":"graph and workflow contracts only"}
        elif a.cmd=="index":result=graph
        elif a.cmd=="node":result={"node":graph["nodes"][a.id],"backlinks":graph["backlinks"][a.id]}
        elif a.cmd=="search":result=retrieve(graph,normalize(read(a.task),graph))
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
                else:result=mark_read(plan,state,graph,a.ids)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print("ERROR: "+str(exc),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
