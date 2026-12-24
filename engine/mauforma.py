#!/usr/bin/env python3
"""Single knowledge/workflow CLI. JSON in/out; task records belong outside the Skill."""
import argparse
import json
import sys
from pathlib import Path
from chapters import chapter_catalog, reading_brief
from discovery import discover
from outcomes import direct_choices
from evidence import contrast, mark_partial, project_checks
from graph import compile_graph, read, retrieve, find_resources, lookup_knowledge, ROOT
from indexing import bundle, audit, render_map
from automatic import automatic_brief
from agent_focus import focus_map, review_routes, route_focus, shortlist
from topic_search import TopicIndex
from selector import selector_focus
from section_search import build_section_index, decision_catalog, focus_sections, search_intents, search_sections, suggest_intents
from sections import excerpt_page, find_section, section_text
from editorial import governance
from delivery import execution_view, open_task, save_state
from workflow import (
    advance, apply_reading_limits, initial_state, make_plan, mark_read, next_step,
    receipt_context, record_progress, remaining_reading, replan, rewind, task_search,
    validate_catalogs, workflow_revision,
)


def add_paging(parser):
    parser.add_argument("--byte-budget", "--token-budget", dest="token_budget", type=int,
                        help="maximum UTF-8 bytes per page")
    parser.add_argument("--cursor", help="resume a budgeted reading from its returned next_cursor")


def print_reading(body, args, context=None):
    if args.token_budget is None:
        if args.cursor is not None:
            raise ValueError("--cursor requires --token-budget")
        print(body, end="")
    else:
        page = excerpt_page(body, args.token_budget, args.cursor)
        if context is not None:
            page["receipt"]["context"] = context
        print(json.dumps(page, ensure_ascii=False, indent=2))
    return 0

def stdio_selector(instruction, request):
    print(json.dumps({"selector": instruction, "request": request}, ensure_ascii=False), flush=True)
    reply = sys.stdin.readline(4097)
    if not reply.endswith("\n") or len(reply) > 4096:
        raise ValueError("Expected a newline-terminated selector answer")
    return json.loads(reply)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    decisions = sub.add_parser("decisions", help="list design decisions for focused reading")
    catalog = decisions.add_mutually_exclusive_group()
    catalog.add_argument("--shortlist", metavar="REQUEST",
                         help="suggest up to six chapter codes for a single outcome")
    catalog.add_argument("--chapters", nargs="*", metavar="KEY",
                         help="list direct chapter choices or expand selected guide keys")
    catalog.add_argument("--focus-index", nargs="*", metavar="CODE",
                         help="list guide directories or expand their chapter labels without line inventories")
    catalog.add_argument("--focus-map", nargs="*", metavar="CODE",
                         help="compact topic codes for the active reader, or expand selected guides")
    catalog.add_argument("--outcomes", action="store_true", help="one selectable responsibility per guide")
    sub.add_parser("index")
    sub.add_parser("legacy-index")
    knowledge_audit = sub.add_parser("audit-knowledge")
    knowledge_audit.add_argument("--fail-on-stale-review", action="store_true",
                                 help="return an error when reviewed guide text has changed")
    knowledge_audit.add_argument("--require-full-review", action="store_true",
                                 help="require a current whole-guide review for every guide")
    build=sub.add_parser("build-index");build.add_argument("out",type=Path)
    prepare = sub.add_parser("semantic-index", help="encode local bilingual guide topics with a pinned offline model")
    prepare.add_argument("directory", type=Path)
    sub.add_parser("validate")
    n=sub.add_parser("node");n.add_argument("id")
    m=sub.add_parser("map");m.add_argument("domain")
    for cmd in ("resource","lookup","search-sections"):
        resource=sub.add_parser(cmd);resource.add_argument("query");resource.add_argument("--framework");resource.add_argument("--mode");resource.add_argument("--allow",action="append",default=[]);resource.add_argument("--media",action="append",default=[]);resource.add_argument("--gpu",action="store_true")
        if cmd=="search-sections":
            resource.add_argument("--semantic-index", type=Path, help="use a prepared local semantic directory")
            resource.add_argument("--selector-stdio", action="store_true",
                                  help="exchange JSON lines with a caller-provided chapter selector")
            resource.add_argument("--brief", action="store_true", help="return bounded source text for automatic Focus or explicit goals")
            resource.add_argument("--need", action="append", nargs=2, metavar=("QUOTE", "BEHAVIOR"),
                                  help="shortlist candidate chapters for one exact span and its interpretation")
            resource.add_argument("--partial", action="append", type=int, metavar="NUMBER",
                                  help="retain a useful chapter and flag its remaining gap")
            resource.add_argument("--cue", action="append", nargs=2, metavar=("NUMBER", "BEHAVIOR"),
                                  help="compare source passages for a brief goal using a semantic paraphrase")
            resource.add_argument("--compound", action="store_true",
                                  help="prioritize each routed outcome within one shared 4096-byte brief")
            resource.add_argument("--route", action="append", nargs=2, metavar=("CODES", "QUOTE"),
                                  help="read comma-separated CODE or CODE@LINE choices for a verbatim request span")
            resource.add_argument("--goal", action="append", nargs=2, metavar=("KEY", "QUOTE"),
                               help="tie an outcome key or ? to an exact phrase in the request")
            resource.add_argument("--decision", action="append", default=[], help="prioritize a named design decision in Focus")
            resource.add_argument("--focus", action="store_true", help="suggest up to three chapters across issues")
            resource.add_argument("--intent", action="append", default=[], help="add a separately phrased issue to the compound retrieval")
            resource.add_argument("--auto-intents", action="store_true", help="propose query clauses for review")
            resource.add_argument("--explain", action="store_true", help="include ranking contributions")
    sec=sub.add_parser("sections");sec.add_argument("id")
    excerpt=sub.add_parser("excerpt");excerpt.add_argument("id");excerpt.add_argument("section")
    excerpt.add_argument("--direct", action="store_true", help="show the section's own text without subheadings")
    add_paging(excerpt)
    for cmd in ("search","plan"):
        pl=sub.add_parser(cmd);pl.add_argument("task",type=Path)
        if cmd == "search":
            pl.add_argument("--semantic-index", type=Path, help="use a prepared local semantic directory")
            pl.add_argument("--goal", action="append", nargs=2, metavar=("KEY", "QUOTE"),
                               help="tie an outcome key or ? to an exact phrase in the request")
            pl.add_argument("--decision", action="append", default=[], help="prioritize a named design decision in Focus")
            pl.add_argument("--focus", action="store_true", help="combine task routing with compact chapter suggestions")
            pl.add_argument("--intent", action="append", default=[], help="supply a design concern for focused retrieval")
            pl.add_argument("--explain", action="store_true", help="include discovery ranking contributions")
    start = sub.add_parser("start", help="open a confirmed task or resume its saved progress")
    start.add_argument("task", type=Path)
    start.add_argument("directory", type=Path)
    start.add_argument("--reading-budget", type=int)
    start.add_argument("--task-byte-target", type=int)
    st=sub.add_parser("init");st.add_argument("plan",type=Path)
    rp=sub.add_parser("replan");rp.add_argument("plan",type=Path);rp.add_argument("state",type=Path);rp.add_argument("task",type=Path)
    for cmd in ("next","complete","rewind","read","remaining","progress"):
        s=sub.add_parser(cmd);s.add_argument("plan",type=Path);s.add_argument("state",type=Path)
        if cmd in {"complete","rewind","progress"}:s.add_argument("step")
        if cmd == "progress":
            s.add_argument("--saved", required=True, help="what is already on disk")
            s.add_argument("--next", required=True, dest="next_action", help="first unfinished action")
            s.set_defaults(checkpoint=True, task_byte_target=None, reading_budget=None)
        if cmd=="complete":s.add_argument("evidence",type=Path)
        if cmd=="read":
            s.add_argument("ids",nargs="+")
            s.add_argument("--section",action="append",default=[],help="record an inspected required section of a single guide")
            s.add_argument("--pages", type=Path, help="JSON array of ordered receipts for one section or whole guide")
            s.add_argument("--require-bound-receipts", action="store_true",
                           help="require page receipts from this plan, graph, step and reading scope")
            s.add_argument("--source", action="append", default=[], help="record an inspected accompanying source path")
        if cmd=="remaining":
            s.add_argument("id", help="guide offered in the current reading batch")
            s.add_argument("--section", help="read one currently required section instead of the remaining whole guide")
            add_paging(s)
        if cmd in {"next","read","remaining"}:s.add_argument("--step",dest="ready_step")
        if cmd in {"read", "complete", "rewind"}:
            s.add_argument("--checkpoint", action="store_true",
                           help="atomically replace the state file and return a compact next step")
        if cmd=="next":
            s.add_argument("--compact", action="store_true", help="show current work and pause at the task byte target")
        if cmd in {"next", "read", "complete", "rewind"}:
            s.add_argument("--reading-budget", type=int, help="offer a reading batch sized in UTF-8 bytes")
            s.add_argument("--task-byte-target", type=int, help="compare reading recorded so far with a task-wide byte target")
    a=p.parse_args()
    if getattr(a, "need", None) and (not a.focus or a.goal or a.decision or a.intent or a.auto_intents
                                     or a.explain or a.brief):
        p.error("--need requires --focus and is separate from other reading and ranking options")
    if (getattr(a, "cue", None) or getattr(a, "partial", None)) and not (a.brief and a.goal):
        p.error("--cue and --partial require --brief with --goal")
    if getattr(a, "brief", False) and (not a.focus or a.explain or a.intent or a.decision or a.auto_intents):
        p.error("--brief requires --focus alone or with --goal")
    if getattr(a, "compound", False) and not a.route:
        p.error("--compound requires explicit --route choices")
    if getattr(a, "route", None) and (not a.brief or a.goal or a.semantic_index or a.selector_stdio):
        p.error("--route requires --focus --brief and cannot be mixed with another selector")
    if getattr(a, "selector_stdio", False) and (not a.brief or a.goal or a.semantic_index):
        p.error("--selector-stdio requires automatic --focus --brief without an index or goals")
    if getattr(a, "goal", None) and (not a.focus or a.decision or a.intent or getattr(a, "auto_intents", False)):
        p.error("--goal requires --focus and cannot be mixed with decision or intent flags")
    if getattr(a, "decision", None) and not a.focus:
        p.error("--decision requires --focus")
    if a.cmd == "search" and (a.intent or a.explain or a.semantic_index) and not a.focus:
        p.error("task discovery options --intent, --semantic-index and --explain require --focus")
    if a.cmd in {"read", "complete", "rewind"} and not a.checkpoint and (
            a.reading_budget is not None or a.task_byte_target is not None):
        p.error("reading limits on state updates require --checkpoint")
    try:
        focus = getattr(a, "focus", False)
        catalog_read = any(getattr(a, name, None) is not None
                           for name in ("shortlist", "focus_map", "focus_index"))
        lines = {} if focus or a.cmd == "search-sections" or catalog_read else None
        graph=compile_graph(check_compatibility=a.cmd!="legacy-index", guide_lines=lines)
        semantic = None
        if a.cmd == "semantic-index" or getattr(a, "semantic_index", None):
            from semantic_search import SemanticIndex
            prepare_index = a.cmd == "semantic-index"
            semantic = SemanticIndex(graph, a.directory if prepare_index else a.semantic_index, build=prepare_index)
        if a.cmd == "semantic-index":
            result = {"revision": semantic.revision, "topic_pairs": len(semantic.keys)}
        elif a.cmd=="validate":
            validate_catalogs(graph)
            governance(graph)
            for domain in {n["domain"] for n in graph["nodes"].values()}:
                if (ROOT/"maps"/(domain+".md")).read_text(encoding="utf-8")!=render_map(graph,domain):raise ValueError("Stale generated domain map: "+domain)
            result={"nodes":len(graph["nodes"]),"relations":len(graph["relations"]),"status":"PASS","scope":"graph and workflow contracts only"}
        elif a.cmd=="decisions":
            if a.shortlist is not None:
                print("Candidates only. Check the fit or expand with --focus-index.")
                for row in shortlist(graph, a.shortlist, lines):
                    print(row)
                return 0
            if a.focus_map is not None or a.focus_index is not None:
                compact = a.focus_index is not None
                previous = None
                for code, owner, direct, label in focus_map(graph, a.focus_index if compact else a.focus_map, lines, compact=compact):
                    if owner != previous:
                        print("[" + owner.removeprefix("guide.") + "]")
                        previous = owner
                    if not direct and not any(s["level"] > 1 for s in graph["sections"][owner]):
                        print("Whole guide only | " + graph["nodes"][owner]["path"] + " | " + label)
                    else:
                        print(code + (" " if direct else "+ ") + label)
                return 0
            if a.chapters is not None:
                for name, purpose in chapter_catalog(graph, a.chapters):
                    print(f"{name} — {purpose}")
                return 0
            for name, purpose in decision_catalog(graph).items():
                if bool(graph["retrieval_concepts"][name].get("manual")) == a.outcomes:
                    print(f"{name} — {purpose}")
            return 0
        elif a.cmd=="index":result=graph
        elif a.cmd=="legacy-index":result=graph["legacy_projection"]
        elif a.cmd=="build-index":result=bundle(graph,a.out)
        elif a.cmd=="audit-knowledge":result=audit(graph)
        elif a.cmd=="node":result={"node":graph["nodes"][a.id],"backlinks":graph["backlinks"][a.id]}
        elif a.cmd in {"resource","lookup","search-sections"}:
            cfg=read(ROOT/"core/architecture.json")
            if set(a.allow)-set(cfg["permissions"]) or a.framework and a.framework not in cfg["frameworks"] or a.mode and a.mode not in cfg["modes"]:raise ValueError("Unknown resource constraint")
            finder={"resource":find_resources,"lookup":lookup_knowledge,"search-sections":search_sections}[a.cmd]
            task={"framework":a.framework,"mode":a.mode,"permissions":a.allow,"media":a.media,"gpu":a.gpu}
            if a.cmd=="search-sections":
                direct = direct_choices(graph, a.query, a.goal, task) if a.brief and a.goal and semantic is None else None
                if a.route:
                    result = route_focus(graph, a.query, task, a.route, lines, compound=a.compound)
                elif direct is not None:
                    result = direct
                else:
                    index = build_section_index(graph, guide_lines=lines, semantic=semantic)
                    intents = a.intent or (suggest_intents(a.query) if a.auto_intents else [])
                    if a.need:
                        result = discover(graph, a.query, a.need, task, index, lines)
                    elif a.selector_stdio:
                        result = selector_focus(graph, a.query, task, index, stdio_selector)
                    elif focus:
                        result = focus_sections(graph, a.query, task, index=index, intents=a.intent, decisions=a.decision, goals=a.goal, explain=a.explain)
                    elif intents:
                        result=search_intents(graph,a.query,intents,task,explain=a.explain,index=index,
                                              explicit=bool(a.intent))
                        result["intents_need_confirmation"] = not a.intent
                    else:
                        result=search_sections(graph,a.query,task,explain=a.explain,index=index)
                if a.brief and not a.goal:
                    topics = TopicIndex(graph) if a.route else index.topics
                    result = automatic_brief(result, graph, lines, topics)
                    if a.route:
                        review_routes(result)
                elif a.brief:
                    result = reading_brief(result, graph, lines)
                    if a.partial:
                        mark_partial(result, a.partial)
                    if a.cue:
                        contrast(result, graph, lines, task, a.cue)
                    project_checks(result)
            else:
                result=finder(graph,a.query,task)
        elif a.cmd=="sections":result=graph["sections"][a.id]
        elif a.cmd=="excerpt":
            h=find_section(graph,a.id,a.section)
            lines=(ROOT/graph["nodes"][a.id]["path"]).read_text(encoding="utf-8").splitlines()
            return print_reading(section_text(lines,h,direct=a.direct),a)
        elif a.cmd=="map":
            print(render_map(graph,a.domain),end="")
            return 0
        elif a.cmd=="search":
            raw = read(a.task)
            result = task_search(raw,graph)
            if focus:
                index = build_section_index(graph, guide_lines=lines, semantic=semantic)
                constraints = {"permissions": raw.get("permissions", []), "framework": raw.get("framework"),
                               "mode": raw.get("mode"), "gpu": raw.get("gpu", False), "media": raw.get("media", [])}
                result = {k: v for k,v in result.items() if k not in {"rule_details","candidate_details","repository_checks"}}
                result["discovery"] = focus_sections(graph, raw["query"], constraints, index=index,
                                                     intents=a.intent, decisions=a.decision, goals=a.goal, explain=a.explain)
        elif a.cmd=="start":
            result = open_task(make_plan(read(a.task),graph), a.directory, graph,
                               batch=a.reading_budget, target=a.task_byte_target)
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
                if a.cmd=="next" and a.compact:
                    result=execution_view(plan,state,graph,a.ready_step,
                                          batch=a.reading_budget,target=a.task_byte_target)
                elif a.cmd=="next":
                    result=apply_reading_limits(next_step(plan,state,graph,a.ready_step), state,
                                                batch_limit=a.reading_budget,target=a.task_byte_target)
                elif a.cmd=="progress":
                    result = record_progress(plan,state,graph,a.step,a.saved,a.next_action)
                    a.ready_step = a.step
                elif a.cmd=="complete":result=advance(plan,state,graph,a.step,read(a.evidence))
                elif a.cmd=="rewind":result=rewind(plan,state,a.step)
                elif a.cmd=="replan":result=replan(plan,state,read(a.task),graph)
                elif a.cmd=="remaining":
                    body = remaining_reading(plan,state,graph,a.id,a.ready_step,section=a.section)
                    step = next_step(plan,state,graph,a.ready_step)["step"]["id"]
                    return print_reading(body,a,receipt_context(plan,step,a.id,a.section))
                else:
                    receipts = read(a.pages) if a.pages else None
                    if a.pages and not isinstance(receipts, list):
                        raise ValueError("--pages expects a JSON array of page receipts")
                    result=mark_read(plan,state,graph,a.ids,a.ready_step,a.section,receipts=receipts,
                                     require_bound=a.require_bound_receipts,sources=a.source)
                if getattr(a, "checkpoint", False):
                    if a.task_byte_target is not None:
                        result = {**result, "reading_target": a.task_byte_target}
                    view = execution_view(plan, result, graph, getattr(a, "ready_step", None),
                                          batch=a.reading_budget, target=a.task_byte_target)
                    if a.cmd == "read" and view.get("task_reading", {}).get("target_exceeded"):
                        raise ValueError("Reading exceeds task byte target. State unchanged")
                    save_state(a.state, state, result)
                    result = {**view, "checkpoint_saved": True}
        compact = focus or a.cmd == "start" or getattr(a, "compact", False) or getattr(a, "checkpoint", False)
        print(json.dumps(result,ensure_ascii=False,indent=None if compact else 2))
        if a.cmd == "audit-knowledge":
            reviews = result["governance"]["guide_review"]
            if a.require_full_review:
                incomplete = [key for key, row in reviews.items() if row["status"] != "full-reviewed"]
                if incomplete:
                    print(f"Current whole-guide review required for {len(incomplete)} guides; see the JSON audit.",
                          file=sys.stderr)
                    return 1
            if a.fail_on_stale_review and (outdated := [key for key, row in reviews.items()
                                                      if row["status"] == "needs-recheck"]):
                print("Review changed guide text for: " + ", ".join(outdated), file=sys.stderr)
                return 1
        return 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print("ERROR: "+str(exc),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
