"""Deterministic workflow planning and evidence-aware state transitions.
The external Agent performs design and tool actions; this module cannot certify them.
"""
from __future__ import annotations
import hashlib
import json
from graph import ROOT, compatible, read, retrieve, node_resources
from sections import find_section, section_text, unread_text, verify_page_coverage

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def catalogs(root=ROOT):
    return tuple(read(root/p)[key] for p,key in (
        ("workflows/templates/catalog.json","templates"),
        ("workflows/steps/catalog.json","steps"),
        ("workflows/modules/catalog.json","modules")))

def workflow_revision(root=ROOT):
    return digest({"catalogs":catalogs(root),"composable":composable_modules(root),"reading_protocol":4})

def composable_modules(root=ROOT):
    return read(root/"workflows/modules/composable.json")["modules"]

def suggest_templates(raw):
    """Explicit context classification, never infer execution permission from free text."""
    intent=raw.get("intent")
    scope=raw.get("scope")
    if intent not in {"create","redesign","refine","fix","component","motion","visual","review","fidelity"}:
        raise ValueError("Before template selection, provide confirmed intent")
    if scope not in {"product","page","local"}:raise ValueError("Confirm product, page or local scope")
    chosen={"create":"product-creation" if scope=="product" else "page-creation",
            "redesign":"product-redesign" if scope=="product" else "page-refinement",
            "refine":"product-redesign" if scope=="product" else "page-refinement" if scope=="page" else "localized-fix",
            "fix":"localized-fix","component":"component-engineering","motion":"motion-engineering",
            "visual":"visual-engineering","review":"design-audit","fidelity":"reference-fidelity"}[intent]
    return [chosen]

def task_search(raw,graph,root=ROOT):
    raw=dict(raw)
    confirmed="template" in raw
    choices=[raw["template"]] if "template" in raw else suggest_templates(raw)
    raw["template"]=choices[0]
    task=normalize(raw,graph,root)
    edit = catalogs(root)[0][task["template"]]["edit"]
    return {**retrieve(graph,task),"suggested_templates":choices,"template_confirmed": confirmed,
            "requires_agent_review":True,
            "work_module_candidates":[key for key,m in composable_modules(root).items()
                if (edit or m.get("audit_step")) and m["signal"] in task["signals"] and m["signal"] not in task["excluded"]]}

def normalize(raw,graph,root=ROOT):
    templates,_,_=catalogs(root);config=read(root/"core/architecture.json")
    allowed={"intent","scope","template","query","signals","excluded","permissions","selected","observed","declined","framework","mode","gpu","media","broad","ui","work_modules","work_links"}
    if set(raw)-allowed:raise ValueError("Unknown task fields: "+str(sorted(set(raw)-allowed)))
    template=raw.get("template")
    if "intent" in raw or "scope" in raw:
        if template not in suggest_templates(raw):raise ValueError("Template conflicts with confirmed intent/scope")
    if template not in templates:raise ValueError("Choose an explicit workflow template")
    t=templates[template]
    query=raw.get("query","")
    if not isinstance(query,str) or not query.strip():raise ValueError("Task query is required")
    result={"template":template,"query":query,"framework":raw.get("framework"),"mode":raw.get("mode"),
            "broad":t["broad"],"ui":t["ui"],"gpu":raw.get("gpu",False)}
    if result["framework"] is not None and result["framework"] not in config["frameworks"]:raise ValueError("Unknown framework")
    if result["mode"] is not None and result["mode"] not in config["modes"]:raise ValueError("Unknown product mode")
    if not isinstance(result["gpu"],bool):raise ValueError("gpu must be boolean")
    for field in ("signals","excluded","permissions","selected","observed","declined","media","work_modules"):
        value=raw.get(field,[])
        if not isinstance(value,list) or not all(isinstance(x,str) for x in value):raise ValueError("Expected string array: "+field)
        result[field]=list(dict.fromkeys(value))
    topics={k[6:] for k,n in graph["nodes"].items() if n["type"]=="topic"}
    if (set(result["signals"])|set(result["excluded"]))-topics:raise ValueError("Unknown topic")
    if set(result["signals"])&set(result["excluded"]):raise ValueError("Conflicting signals")
    if set(result["permissions"])-set(config["permissions"]):raise ValueError("Unknown permission")
    if set(result["selected"])&set(result["observed"]):raise ValueError("Distinguish newly selected and existing observed capabilities")
    if raw.get("broad",t["broad"])!=t["broad"] or raw.get("ui",t["ui"])!=t["ui"]:raise ValueError("Cannot override template scope")
    if result["selected"] and not t["edit"]:raise ValueError("Review cannot activate implementation modules; inspect existing capabilities via confirmed signals")
    if "intent" in raw:result.update(intent=raw["intent"],scope=raw["scope"])
    # Broad design necessarily covers composition, components and actual stack.
    if t["broad"] and t["edit"]:
        for signal in ("layout","components","framework","visual","interaction"):
            if signal in result["excluded"]:raise ValueError("Broad design cannot exclude baseline topic: "+signal)
            if signal not in result["signals"]:result["signals"].append(signal)
    if template=="reference-fidelity":
        if {"fidelity","reference"}&set(result["excluded"]):raise ValueError("Fidelity task cannot exclude its required source mapping")
        for signal in ("fidelity","reference"):
            if signal not in result["signals"]:result["signals"].append(signal)
    if template=="motion-engineering" and "motion" in result["excluded"]:raise ValueError("Motion task cannot exclude motion")
    if template=="component-engineering" and "components" in result["excluded"]:raise ValueError("Component task cannot exclude components")
    if template=="motion-engineering" and "motion" not in result["excluded"] and "motion" not in result["signals"]:result["signals"].append("motion")
    if template=="component-engineering" and "components" not in result["excluded"] and "components" not in result["signals"]:result["signals"].append("components")
    catalog=composable_modules(root)
    for key in result["work_modules"]:
        if key not in catalog:raise ValueError("Unknown work module: "+key)
        if not t["edit"] and not catalog[key].get("audit_step"):raise ValueError("Work module has no audit step")
        signal=catalog[key]["signal"]
        if signal not in result["signals"] or signal in result["excluded"]:
            raise ValueError("Work module requires a confirmed applicable signal: "+key)
    # Canonical order independent of the Agent's JSON selection order.
    result["work_modules"]=sorted(result["work_modules"])
    selected_steps={catalog[k]["step" if t["edit"] else "audit_step"] for k in result["work_modules"]}
    links=raw.get("work_links",[])
    if not isinstance(links,list):raise ValueError("Expected work_links array")
    edges=set()
    for link in links:
        if not isinstance(link,dict) or set(link)!={"before","after"} or not all(isinstance(v,str) for v in link.values()):
            raise ValueError("Each work link needs before and after step IDs")
        a,b=link["before"],link["after"]
        if a==b or {a,b}-selected_steps:raise ValueError("Work links must join distinct explicitly selected module steps")
        edges.add((a,b))
    result["work_links"]=[{"before":a,"after":b} for a,b in sorted(edges)]
    order_specialists(sorted(selected_steps),result["work_links"])
    return result

def order_specialists(seq,links):
    remaining=list(seq);ordered=[]
    deps={key:{e["before"] for e in links if e["after"]==key} for key in seq}
    while remaining:
        ready=next((key for key in remaining if deps[key]<=set(ordered)),None)
        if ready is None:raise ValueError("Cyclic specialist work links")
        remaining.remove(ready);ordered.append(ready)
    return ordered

def validate_catalogs(graph,root=ROOT):
    templates,steps,modules=catalogs(root)
    modes = set(read(root / "core/architecture.json")["modes"])
    for key,s in steps.items():
        if "mode_actions" in s:
            actions = s["mode_actions"]
            if (not isinstance(actions, dict) or set(actions) != modes
                    or any(not isinstance(line, str) or not line.strip() for line in actions.values())):
                raise ValueError("Invalid product mode guidance: " + key)
        if not s.get("actions") or not s.get("completion"):raise ValueError("Step must explain execution and completion: "+key)
        if not s["produces"] or len(set(s["produces"]))!=len(s["produces"]):raise ValueError("Missing/duplicate outputs: "+key)
        if any("topic."+t not in graph["nodes"] for t in s["topics"]):raise ValueError("Unknown step topic: "+key)
        primary = {g for topic in s["topics"] for g in graph["nodes"]["topic."+topic]["relations"]["primary"]}
        for guide, ids in s.get("reading_sections", {}).items():
            available = {h["id"] for h in graph["sections"].get(guide, [])}
            if (guide not in primary or not isinstance(ids, list) or not ids
                    or len(set(ids)) != len(ids) or set(ids) - available):
                raise ValueError("Invalid step reading sections: " + key)
    for name,t in templates.items():
        seq=t["steps"]
        if not seq or len(seq)!=len(set(seq)) or set(seq)-steps.keys() or seq[0]!="investigate" or seq[-1]!="report" or "verify" not in seq:raise ValueError("Invalid workflow: "+name)
        if t["edit"]!=("implement" in seq):raise ValueError("Edit scope mismatch: "+name)
        if t["edit"] and seq.index("implement")>seq.index("verify"):raise ValueError("Implementation after verification")
    for cap,m in modules.items():
        if cap not in graph["nodes"] or graph["nodes"][cap]["type"]!="capability" or set(m["steps"])-steps.keys() or m["before"] not in steps:raise ValueError("Invalid module: "+cap)
    for name,m in composable_modules(root).items():
        if ("topic."+m["signal"] not in graph["nodes"] or m["step"] not in steps
                or steps[m["step"]]["kind"]!="work" or m["before"]!="resources"
                or m["signal"] not in steps[m["step"]]["topics"]):
            raise ValueError("Invalid composable work module: "+name)
        if graph["nodes"]["topic."+m["signal"]].get("permission"):
            raise ValueError("Protected topics require capability modules: "+name)
        if "audit_step" in m:
            audit = steps.get(m["audit_step"], {})
            if audit.get("kind") != "audit" or m["signal"] not in audit["topics"]:
                raise ValueError("Invalid read-only module step: " + name)
    return True

def make_plan(raw,graph,root=ROOT):
    task=normalize(raw,graph,root)
    validate_catalogs(graph,root)
    retrieval=retrieve(graph,task)
    templates,steps,modules=catalogs(root)
    t=templates[task["template"]]
    seq=list(t["steps"])
    # Broad design branches share investigation and converge on one actual design decision.
    branches=["composition-design","interaction-design","art-direction"]
    if task["broad"] and "design" in seq:
        at=seq.index("design");seq[at:at]=branches
    for cap in retrieval["selected"]:
        if cap not in modules:continue
        m=modules[cap]
        anchor=m["before"]
        if anchor not in seq:
            # A narrow fix can grow only when an explicitly selected capability requires it.
            seq.insert(seq.index("implement"),anchor)
        pos=seq.index(anchor)
        for name in m["steps"]:
            if name not in seq:seq.insert(pos,name);pos+=1
    extra=composable_modules(root)
    module_field = "step" if t["edit"] else "audit_step"
    for key in task["work_modules"]:
        m=extra[key]
        anchor = m["before"] if t["edit"] else "verify"
        if anchor not in seq:seq.insert(seq.index("implement"),anchor)
        if m[module_field] not in seq:seq.insert(seq.index(anchor),m[module_field])
    plan=[]
    specialist_steps={name for m in modules.values() for name in m["steps"]}|{m[module_field] for m in extra.values() if module_field in m}
    if task["work_links"]:
        positions=[i for i,key in enumerate(seq) if key in specialist_steps]
        if positions!=list(range(positions[0],positions[-1]+1)):
            raise ValueError("Cannot link separated specialist phases")
        ordered=order_specialists([seq[i] for i in positions],task["work_links"])
        for i,key in zip(positions,ordered):seq[i]=key
    # Reuse the scheduled phases' reading contracts when a broad preliminary
    # or integration step pulls in the same guides before or after those phases.
    design_reading = {}
    for key in seq:
        for guide, sections in steps[key].get("reading_sections", {}).items():
            design_reading.setdefault(guide, set()).update(sections)
    discovery = task["template"] in {"product-creation", "page-creation", "product-redesign"} or "overview" in task["signals"]
    design_topics = {f"topic.{topic}" for phase in branches if phase in seq for topic in steps[phase]["topics"]}
    for i,key in enumerate(seq):
        step=steps[key]
        supplemental = []
        ids=[]
        if key=="investigate":ids=["policy.authority","policy.evidence"]
        elif step["kind"]=="verification":ids=retrieval["active_rules"]+retrieval["verification"]
        elif key=="report":ids=["policy.evidence"]
        elif key=="locate" and task["template"]=="localized-fix":
            # Diagnose with confirmed topics. Implementation still requires every
            # active rule, even when there is no separate resource-selection step.
            ids=["policy.authority","policy.evidence",*retrieval["topics"]]
        elif key in {"locate","design","resources","implement","reference"}:ids=retrieval["active_rules"]+retrieval["topics"]
        else:ids=[k for k in retrieval["topics"] if k[6:] in step["topics"]]
        # Default topics are step-specific; no implicit permission expansion.
        ids+=["topic."+x for x in step["topics"] if x not in task["excluded"] and "topic."+x not in retrieval["blocked"] and (not graph["nodes"]["topic."+x].get("permission") or "topic."+x in retrieval["topics"])]
        if key == "investigate" and not discovery:
            ids = [node for node in ids if node != "topic.overview"]
        if key in {"locate", "reference", "design"} and task["broad"]:
            # Scheduled design branches supply these decisions to integration.
            # Independently required rule sources are still listed by ID.
            ids = [node for node in ids if node not in design_topics]
        if key in branches and "rule.content-first" in retrieval["active_rules"] and key == "composition-design":
            ids.append("rule.content-first")
        focused_verification = bool(task["work_modules"]) or not task["broad"]
        if (step["kind"] == "verification" and focused_verification and "audit" not in task["signals"]
                and "topic.audit" in ids):
            ids = [node for node in ids if node != "topic.audit"]
            supplemental = graph["nodes"]["topic.audit"]["relations"]["primary"]
        if key=="resources":ids+=retrieval["selected"]+retrieval["observed"]
        if key=="implement":ids+=retrieval["selected"]+retrieval["observed"]
        deps=[seq[i-1]] if i else []
        if key in branches:
            deps=[seq[seq.index(branches[0])-1]]
        elif key=="design" and all(x in seq for x in branches):deps=branches[:]
        elif key in specialist_steps and i and seq[i-1] in specialist_steps:
            j=i-1
            while j>=0 and seq[j] in specialist_steps:j-=1
            deps=[seq[j]] if j>=0 else []
        elif key in {"resources","verify"} and i and seq[i-1] in specialist_steps:
            j=i-1
            while j>=0 and seq[j] in specialist_steps:j-=1
            deps=seq[j+1:i]
        deps=list(dict.fromkeys(deps+[e["before"] for e in task["work_links"] if e["after"]==key]))
        actions = list(step["actions"])
        mode_action = step.get("mode_actions", {}).get(task["mode"])
        if mode_action:
            actions.append(mode_action)
        plan.append({"id":key,"title":step["title"],"depends_on":deps,"produces":step["produces"],
                     "actions":actions,"completion":step["completion"],"kind":step["kind"],"knowledge":list(dict.fromkeys(ids)),
                     "obligations":retrieval["verification"] if step["kind"]=="verification" else []})
        sections = step.get("reading_sections")
        if key in {"design", "implement", "resources"} and task["broad"]:
            sections = {guide: sorted(ids) for guide, ids in design_reading.items()}
        if sections:
            sections = dict(sections)
            if "workspace" in task["signals"]:
                sections.pop("guide.product-experience-integration", None)
            navigation = "guide.navigation-architecture"
            if navigation in sections and task["template"] == "page-refinement" and "navigation" not in task["signals"]:
                # Keep navigation state and authority checks while inheriting the layout.
                sections[navigation] = [part for part in sections[navigation] if part not in {
                    "s-1-strategy-map-not-a-rigid-numeric-formula", "s-2-real-ia-choices-not-three-skins-of-one-component",
                }]
            plan[-1]["reading_sections"] = sections
        if supplemental:
            plan[-1]["supplemental_knowledge"] = supplemental
    # Validate the actual generated dependency graph, not just template lists.
    available=set()
    for s in plan:
        if s["id"] in available or set(s["depends_on"])-available:raise ValueError("Invalid generated workflow dependency: "+s["id"])
        available.add(s["id"])
    mandatory=set()
    specialist_signals = {extra[k]["signal"] for k in task["work_modules"]}
    for key in retrieval["active_rules"]:
        node=graph["nodes"][key]
        if (node["scope"] in {"global","ui","broad","capability"}
                or specialist_signals.intersection(node.get("signals", []))):
            mandatory.update(node.get("relations",{}).get("verified_by",[]))
    for cap in retrieval["selected"] + retrieval["observed"]:
        mandatory.update(graph["nodes"][cap]["relations"].get("verified_by", []))
    result={"schema":1,"graph_revision":graph["revision"],"workflow_revision":workflow_revision(root),"task":task,"retrieval":retrieval,"steps":plan,"edit_authorized":t["edit"],"mandatory_obligations":sorted(mandatory&set(retrieval["verification"]))}
    result["plan_id"]=digest(result)
    return result

def initial_state(plan):
    return {"schema":1,"plan_id":plan["plan_id"],"completed":{},"loaded":[],"section_reads":{}}


def step_resources(plan, state, graph, step):
    """Credit only the excerpts declared for the current design step or selected source."""
    task = plan["task"]
    knowledge = step["knowledge"]
    loaded = state["loaded"]
    scoped = step.get("reading_sections", {})
    pending = node_resources(graph, task, knowledge, loaded, budget=0) if step.get("kind") == "verification" else None
    if pending is not None:
        # Inspect guides and run the tool through its normal interface. Its
        # source is available separately and isn't a mandatory prose read.
        rows = pending["pending"]
        executables = [row for row in rows if row["type"] == "tool"
                       or row["path"].startswith("verification/tools/")]
        prose = [row for row in rows if row not in executables]
        optional = node_resources(graph, task, step.get("supplemental_knowledge", []), loaded, budget=0)["pending"]
        offered = {row["id"] for row in rows + pending["optional_resources"]}
        return {**pending, "read_now": prose[:3], "pending": prose[3:],
                "verification_tools": executables,
                "optional_resources": pending["optional_resources"] + [row for row in optional if row["id"] not in offered]}
    if step["id"] != "implement":
        if scoped:
            # A topic's curated sections cannot narrow an independent rule,
            # capability, verification obligation or explicit guide request.
            independent = [key for key in knowledge if graph["nodes"][key]["type"] != "topic"]
            whole = {row["id"] for row in node_resources(graph, task, independent, budget=0)["pending"]}
            return scoped_resources(graph, task, knowledge, state,
                                    {guide: ids for guide, ids in scoped.items() if guide not in whole})
        return node_resources(graph, task, knowledge, loaded)

    decisions = state["completed"].get("resources", {}).get("capability_resources", {})
    sources = {key for decision in decisions.values() for key in decision.get("ids", [])}
    if not sources and not scoped:
        return node_resources(graph, task, knowledge, loaded)
    # A guide required independently by a rule, topic or unspecialized source
    # keeps its full reading contract even if a selected component has excerpts.
    baseline = node_resources(graph, task, knowledge, budget=0)
    independent = [key for key in knowledge if graph["nodes"][key]["type"] != "topic"]
    whole = {row["id"] for row in node_resources(graph, task, independent, budget=0)["pending"]}
    whole.update(row["id"] for row in baseline["pending"] if row["id"] not in scoped)
    needed = {guide: set(ids) for guide, ids in scoped.items()}
    for source in sorted(sources):
        required = node_resources(graph, task, [source], budget=0)
        for row in required["pending"]:
            guide = row["id"]
            profile = graph["nodes"][guide].get("reading_sections", {})
            sections = profile.get("by_source", {}).get(source)
            if sections:
                needed.setdefault(guide, set()).update(profile["always"], sections)
            else:
                whole.add(guide)

    return scoped_resources(graph, task, [*knowledge, *sorted(sources)], state,
                            {guide: needed[guide] for guide in needed.keys() - whole})


def scoped_resources(graph, task, knowledge, state, needed):
    credited = list(state["loaded"])
    outstanding = {}
    for guide in sorted(needed):
        records = state.get("section_reads", {}).get(guide, {})
        reviewed = [section for section in graph["sections"][guide]
                    if records.get(section["id"]) == section["fingerprint"]]
        remaining = []
        for section in graph["sections"][guide]:
            if section["id"] in needed[guide] and not any(
                    parent["start"] <= section["start"] and parent["end"] >= section["end"]
                    for parent in reviewed + remaining):
                remaining.append(section)
        if remaining:
            outstanding[guide] = [{"id": s["id"], "title": s["title"], "start": s["start"], "end": s["end"]} for s in remaining]
        else:
            credited.append(guide)

    resources = node_resources(graph, task, knowledge, credited)
    for row in resources["read_now"] + resources["pending"]:
        if row["id"] in outstanding:
            row["required_sections"] = outstanding[row["id"]]
    return resources

def validate_state(plan,state,graph=None):
    if state.get("schema")!=1 or state.get("plan_id")!=plan["plan_id"]:raise ValueError("State belongs to a different plan; replan explicitly")
    complete=state.get("completed",{})
    if not isinstance(complete,dict):raise ValueError("Invalid completed state")
    steps={s["id"]:s for s in plan["steps"]}
    if set(complete)-steps.keys():raise ValueError("Unknown completed step")
    notes = state.get("in_progress", {})
    if not isinstance(notes, dict):
        raise ValueError("Invalid work notes")
    for key, note in notes.items():
        if key not in steps or key in complete or set(steps[key]["depends_on"]) - complete.keys():
            raise ValueError("Work note requires a ready step: " + key)
        if (not isinstance(note, dict) or set(note) != {"saved", "next"}
                or any(not isinstance(value, str) or not value.strip() or len(value) > 600 for value in note.values())):
            raise ValueError("Work notes need saved and next descriptions of 1 to 600 characters")
    if not isinstance(state.get("loaded"),list) or not all(isinstance(k,str) for k in state["loaded"]):raise ValueError("Invalid loaded state")
    if len(set(state["loaded"]))!=len(state["loaded"]):raise ValueError("Duplicate read records")
    if "reading_target" in state and (type(state["reading_target"]) is not int or state["reading_target"] < 4):
        raise ValueError("Invalid saved reading target")
    log = state.get("reading_log", [])
    if (not isinstance(log, list) or any(
            not isinstance(event, dict) or event.get("basis") not in ("host-declared", "page-coverage")
            or any(type(event.get(key)) is not int or event[key] < 0 for key in ("text_bytes", "source_bytes"))
            for event in log)):
        raise ValueError("Invalid reading log")
    if graph is not None:
        for key in state["loaded"]:
            node = graph["nodes"].get(key, {})
            if not node.get("path") or node["type"] == "repository-check" or not compatible(node, plan["task"]):
                raise ValueError("Invalid resource in read records: " + key)
        sources = state.get("source_reads", {})
        if not isinstance(sources, dict):
            raise ValueError("Invalid source file read records")
        for key in state["loaded"]:
            expected = graph["nodes"][key].get("source_files", [])
            if expected and sources.get(key) != expected:
                raise ValueError("Missing accompanying source file read records: " + key)
        records = state.get("section_reads", {})
        if not isinstance(records, dict):
            raise ValueError("Invalid section read records")
        for guide, readings in records.items():
            # A replan may remove a step. Its observations remain valid history;
            # scoped_resources grants credit only against the current requirements.
            current = {s["id"]: s["fingerprint"] for s in graph["sections"].get(guide, [])}
            if not current or not isinstance(readings, dict):
                raise ValueError("Invalid guide in section read records")
            for key, fingerprint in readings.items():
                if key not in current or current[key] != fingerprint:
                    raise ValueError("Stale or unknown section read record")
    for key,evidence in complete.items():
        s=steps[key]
        if set(s["depends_on"])-complete.keys():raise ValueError("Completed step lacks prerequisites: "+key)
        check_evidence(s,evidence,plan)
        if s["kind"]=="verification" and evidence["assessment"]=="failed":raise ValueError("Failed verification cannot be completed")
        if graph is not None and key=="resources":validate_resource_decisions(plan,evidence,graph)
        if graph is not None:
            pending=step_resources(plan,state,graph,s)
            if pending["blocked_required"] or any(n["type"]=="guide" for n in pending["read_now"]+pending["pending"]):raise ValueError("Completed step lacks required knowledge: "+key)
            if key=="implement":
                chosen={k for d in complete.get("resources",{}).get("capability_resources",{}).values() for k in d.get("ids",[])}
                loaded_paths={graph["nodes"][k].get("path") for k in state["loaded"]}
                if any(graph["nodes"][k].get("path") not in loaded_paths for k in chosen):
                    raise ValueError("Completed implementation lacks selected source inspection")
        if (key in {"resources","implement"} or s["kind"]=="verification") and plan["retrieval"]["unresolved_capabilities"]:raise ValueError("Completed step has unresolved capabilities")
        if s["kind"]=="delivery" and evidence["status"]!=delivery_status(plan,complete):raise ValueError("Delivery contradicts recorded checks")
    return True

def check_evidence(step,evidence,plan):
    if not isinstance(evidence, dict) or not isinstance(evidence.get("outputs"), dict):
        raise ValueError("Step evidence requires an outputs object")
    outputs=evidence.get("outputs",{})
    if set(outputs)!=set(step["produces"]) or any(not isinstance(v,str) or not v.strip() for v in outputs.values()):raise ValueError("Missing or invalid step outputs: "+step["id"])
    if step["id"]=="resources":
        decisions=evidence.get("capability_resources",{})
        if not isinstance(decisions,dict):raise ValueError("Capability resource decisions must be an object")
        if set(decisions)!=set(plan["retrieval"]["selected"]):raise ValueError("Resolve each selected capability's resource decision")
        for cap,decision in decisions.items():
            if not isinstance(decision, dict):raise ValueError("Invalid resource decision: "+cap)
            if decision.get("mode") not in {"adopt","adapt","original"} or not isinstance(decision.get("reason"),str) or not decision["reason"].strip():raise ValueError("Resource decision needs mode and reason: "+cap)
            ids=decision.get("ids",[])
            if not isinstance(ids,list) or not all(isinstance(k,str) for k in ids):raise ValueError("Resource IDs must be a list")
            if len(set(ids)) != len(ids):raise ValueError("Duplicate resource IDs: "+cap)
            if decision["mode"]!="original" and not ids:raise ValueError("Adopt/adapt needs actual resource IDs")
            if decision["mode"]=="original" and ids:raise ValueError("Original implementation cannot claim adopted resource IDs")
    if step["kind"]=="verification":
        records=evidence.get("checks",{})
        if not isinstance(records, dict) or not all(isinstance(record, dict) for record in records.values()):
            raise ValueError("Verification checks must be named records")
        if set(records)!=set(step["obligations"]):raise ValueError("Resolve all applicable verification obligations")
        for k,v in records.items():
            if v.get("status") not in {"PASS","FAIL","NOT_TESTED","BLOCKED","NOT_APPLICABLE"} or not isinstance(v.get("evidence"),str) or not v["evidence"].strip():raise ValueError("Missing review evidence: "+k)
        if evidence.get("assessment") not in {"accepted","incomplete","failed"}:raise ValueError("Explicit assessment required")
        mandatory=set(plan.get("mandatory_obligations",[]))
        if any(k in mandatory and v["status"]=="NOT_APPLICABLE" for k,v in records.items()):
            raise ValueError("Mandatory applicable checks cannot be waived as not applicable")
        if evidence["assessment"]=="accepted" and any(v["status"] not in {"PASS","NOT_APPLICABLE"} for v in records.values()):raise ValueError("Accepted verification cannot have unresolved checks")
        if evidence["assessment"]=="incomplete" and not isinstance(evidence.get("blocker"),str):raise ValueError("Incomplete verification must state its blocker")
        if evidence["assessment"]=="incomplete" and not evidence["blocker"].strip():raise ValueError("Incomplete verification must state its blocker")
    if step["kind"]=="delivery":
        if evidence.get("status") not in {"REPORTED","INCOMPLETE"}:raise ValueError("Delivery reports evidence; no automatic VERIFIED claim")

def delivery_status(plan,complete):
    return "INCOMPLETE" if any(complete.get(s["id"],{}).get("assessment")!="accepted" for s in plan["steps"] if s["kind"]=="verification") else "REPORTED"

def capability_resource_ids(graph,cap):
    nodes=graph["nodes"];root=nodes[cap]
    relevant=set()
    def collect(n):
        for rel in ("implemented_by","demonstrated_by","related_to"):
            relevant.update(n.get("relations",{}).get(rel,[]))
    collect(root)
    for key in root.get("relations",{}).get("requires",[]):
        if nodes[key]["type"]=="topic":collect(nodes[key])
    # Expand explicitly linked implementation family members, not arbitrary guide links.
    for key in tuple(relevant):
        if nodes[key]["type"]=="implementation":
            relevant.update(k for k in nodes[key].get("relations",{}).get("related_to",[]) if nodes[k]["type"]=="implementation")
    return relevant

def validate_resource_decisions(plan,evidence,graph):
    from graph import compatible
    for cap,decision in evidence.get("capability_resources",{}).items():
        if cap not in plan["retrieval"]["selected"]:raise ValueError("Unselected capability resource decision: "+cap)
        relevant=capability_resource_ids(graph,cap)
        for key in decision.get("ids",[]):
            n=graph["nodes"].get(key)
            if not n or n["type"] not in {"implementation","study","reference","template","catalog"} or not compatible(n,plan["task"]):raise ValueError("Incompatible selected implementation resource: "+key)
            if key not in relevant:raise ValueError("Resource is not linked to the selected capability: "+key)
            if decision["mode"]=="adopt" and (n["type"]!="implementation" or n.get("usage")=="mechanism-reference-only"):raise ValueError("A study or mechanism reference cannot be directly adopted as an implementation")

def next_step(plan,state,graph,step_id=None):
    validate_state(plan,state,graph)
    if graph["revision"]!=plan["graph_revision"]:raise ValueError("Knowledge graph changed; replan")
    complete=state["completed"]
    ready=[s for s in plan["steps"] if s["id"] not in complete and set(s["depends_on"])<=complete.keys()]
    if step_id is not None and not any(s["id"]==step_id for s in ready):
        raise ValueError("Requested step is not ready: "+step_id)
    step=next((s for s in ready if step_id is None or s["id"]==step_id),None)
    if not step:
        if len(complete)!=len(plan["steps"]):raise ValueError("No executable step; check dependencies")
        return {"status":"finished-recording","automatic_verification":False}
    delivery=delivery_status(plan,complete) if step["kind"]=="delivery" else "REPORTED"
    resources = step_resources(plan, state, graph, step)
    for item in resources["read_now"] + resources["pending"]:
        records = state.get("section_reads", {}).get(item["id"], {})
        if records and "required_sections" not in item:
            reviewed = [section for section in graph["sections"][item["id"]] if section["id"] in records]
            item["reviewed_sections"] = [{k: section[k] for k in ("id", "start", "end")} for section in reviewed]
    if step["id"] in state.get("in_progress", {}):
        progress = {"work_note": state["in_progress"][step["id"]]}
    else:
        progress = {}
    return {**progress,"status":"ready","step":step,"ready_steps":[s["id"] for s in ready],"active_rules":plan["retrieval"]["rule_details"],"inputs":{k:complete[k]["outputs"] for k in step["depends_on"]},"resources":resources,"delivery_status":delivery,"automatic_verification":False}


def remaining_reading(plan, state, graph, guide, step_id=None, root=ROOT, *, section=None):
    resources = next_step(plan, state, graph, step_id).get("resources", {})
    for row in resources.get("read_now", []):
        if row["id"] != guide or row["type"] != "guide":
            continue
        raw = (root / row["path"]).read_text(encoding="utf-8")
        required = row.get("required_sections", [])
        if section is not None and any(part["id"] == section for part in required):
            return section_text(raw.splitlines(), find_section(graph, guide, section))
        if section is None and not required:
            return unread_text(raw, row.get("reviewed_sections", []))
    raise ValueError("Choose an offered whole guide or supply one of its required section IDs")


def receipt_context(plan, step, guide, section=None):
    return {"plan_id": plan["plan_id"], "graph_revision": plan["graph_revision"],
            "step": step, "guide": guide, "section": section}


def budget_reading(resources, text_budget, root=ROOT, *, split_chapters=False):
    """Narrow the offered batch in order, keeping an oversized first item reachable."""
    if text_budget < 4:
        raise ValueError("Use a reading budget of at least four UTF-8 bytes")
    batch = []
    total = 0
    source_total = 0
    for row in resources["read_now"]:
        path = root / row["path"]
        if sections := row.get("required_sections"):
            lines = path.read_text(encoding="utf-8").splitlines()
            cost = 0
            for index, section in enumerate(sections):
                size = len(section_text(lines, section).encode("utf-8"))
                # Keep a guide with required source files together. Splitting it
                # would ask for (and charge for) the same accompanying files twice.
                if (split_chapters and index and not batch and not row["source_files"]
                        and cost + size > text_budget):
                    row = {**row, "required_sections": sections[:index],
                           "pending_sections": len(sections) - index}
                    break
                cost += size
        elif reviewed := row.get("reviewed_sections"):
            cost = len(unread_text(path.read_text(encoding="utf-8"), reviewed).encode("utf-8"))
        else:
            cost = path.stat().st_size
        source_cost = sum((root / source).stat().st_size for source in row["source_files"])
        if batch and total + source_total + cost + source_cost > text_budget:
            break
        batch.append({**row, "text_bytes": cost, "source_bytes": source_cost})
        total += cost
        source_total += source_cost
        if total + source_total >= text_budget or row.get("pending_sections"):
            break
    return {**resources, "read_now": batch,
            "pending": resources["read_now"][len(batch):] + resources["pending"],
            "reading_budget": {"text_bytes": total, "source_bytes": source_total,
                               "limit_bytes": text_budget, "oversize_item": total + source_total > text_budget}}


def reading_totals(state, *, target=None):
    """Count bytes represented by recorded reading claims, scoped to this plan."""
    if target is not None and target < 4:
        raise ValueError("Use a task reading target of at least four bytes")
    events = state.get("reading_log", [])
    text = sum(event["text_bytes"] for event in events)
    sources = sum(event["source_bytes"] for event in events)
    return {"recorded_text_bytes": text, "recorded_source_bytes": sources,
            "page_covered_text_bytes": sum(event["text_bytes"] for event in events if event["basis"] == "page-coverage"),
            "target_bytes": target, "target_exceeded": target is not None and text + sources > target,
            "model_tokens": "UNAVAILABLE"}


def apply_reading_limits(result, state, *, batch_limit=None, target=None, split_chapters=False):
    """Keep required reading reachable when either requested limit is small."""
    resources = result.get("resources")
    if batch_limit is not None and batch_limit < 4:
        raise ValueError("Use a reading budget of at least four UTF-8 bytes")
    if target is not None:
        totals = reading_totals(state, target=target)
        remaining = max(0, target - totals["recorded_text_bytes"] - totals["recorded_source_bytes"])
        totals["remaining_bytes"] = remaining
        result["task_reading"] = totals
        limit = max(4, remaining)
        batch_limit = limit if batch_limit is None else min(batch_limit, limit)
    if resources is not None and batch_limit is not None:
        result["resources"] = budget_reading(resources, batch_limit, split_chapters=split_chapters)
        if target is not None:
            first = next(iter(result["resources"]["read_now"]), {})
            next_bytes = first.get("text_bytes", 0) + first.get("source_bytes", 0)
            totals["minimum_target_increase_bytes"] = max(0, next_bytes - remaining)
            totals["next_batch_status"] = "MANDATORY_OVER_BUDGET" if first and next_bytes > remaining else "WITHIN_TARGET"
    return result

def record_progress(plan, state, graph, step_id, saved, next_action):
    """Replace a ready step's handoff without granting reading or completion credit."""
    next_step(plan, state, graph, step_id)
    notes = state.get("in_progress", {}).copy()
    notes.pop(step_id, None)
    notes[step_id] = {"saved": saved.strip(), "next": next_action.strip()}
    updated = {**state, "in_progress": notes}
    validate_state(plan, updated)
    return updated


def _forget_progress(state, invalidated):
    result = state.copy()
    notes = {k: v for k, v in result.pop("in_progress", {}).items() if k not in invalidated}
    if notes:
        result["in_progress"] = notes
    return result


def advance(plan,state,graph,step_id,evidence):
    item=next_step(plan,state,graph,step_id)
    if item.get("status")!="ready" or item["step"]["id"]!=step_id:raise ValueError("Cannot skip prerequisites or complete a different step")
    step=item["step"]
    check_evidence(step,evidence,plan)
    if (step_id in {"resources","implement"} or step["kind"]=="verification") and plan["retrieval"]["unresolved_capabilities"]:
        raise ValueError(f"Resolve candidate capabilities before {step_id}: "+", ".join(plan["retrieval"]["unresolved_capabilities"]))
    if step_id=="resources":validate_resource_decisions(plan,evidence,graph)
    if item["resources"]["blocked_required"]:raise ValueError("Required knowledge is incompatible: "+str(item["resources"]["blocked_required"]))
    unread=[x["id"] for x in item["resources"]["read_now"]+item["resources"]["pending"] if x["type"]=="guide"]
    if unread:raise ValueError("Read required guides before completing step: "+", ".join(unread))
    if step_id=="implement":
        chosen={k for decision in state["completed"].get("resources",{}).get("capability_resources",{}).values() for k in decision.get("ids",[])}
        loaded_paths={graph["nodes"][k].get("path") for k in state["loaded"]}
        if any(graph["nodes"][k].get("path") not in loaded_paths for k in chosen):raise ValueError("Inspect selected implementation sources before completing implementation")
    if step["kind"]=="delivery" and evidence["status"]!=item["delivery_status"]:raise ValueError("Delivery must disclose incomplete verification")
    if step["kind"]=="verification" and evidence["assessment"]=="failed":raise ValueError("Failed verification: repair or rewind; record incomplete if blocked")
    state={**_forget_progress(state, {step_id}),"completed":{**state["completed"],step_id:evidence}}
    return state

def rewind(plan,state,step_id):
    validate_state(plan,state)
    ids=[s["id"] for s in plan["steps"]]
    if step_id not in ids:raise ValueError("Unknown rewind target")
    invalid={step_id}
    for s in plan["steps"]:
        if set(s["depends_on"])&invalid:invalid.add(s["id"])
    return {**_forget_progress(state, invalid),"completed":{k:v for k,v in state["completed"].items() if k not in invalid}}

def mark_read(plan,state,graph,ids,step_id=None,sections=(), *, receipts=None, require_bound=False, sources=(), root=ROOT):
    validate_state(plan,state)
    if graph["revision"]!=plan["graph_revision"]:raise ValueError("Knowledge graph changed; replan")
    current = next_step(plan,state,graph,step_id)
    available=current.get("resources",{})
    allowed={x["id"] for x in available.get("read_now",[])}
    if not ids or set(ids)-allowed:raise ValueError("Mark only current reading batch after actually reading")
    accompanying = {key: graph["nodes"][key]["source_files"] for key in ids if graph["nodes"][key].get("source_files")}
    if set(sources) != {path for files in accompanying.values() for path in files}:
        raise ValueError("Declare each accompanying source file with --source after inspection")
    if require_bound and receipts is None:
        raise ValueError("Context-bound page receipts are required")
    section_bodies = []
    if sections:
        if len(ids) != 1:
            raise ValueError("Record sections for one guide at a time")
        guide = ids[0]
        item = next(row for row in available["read_now"] if row["id"] == guide)
        if set(sections) - {s["id"] for s in item.get("required_sections", [])}:
            raise ValueError("Section is outside this step's outstanding reading requirements")
        lines = (root / graph["nodes"][guide]["path"]).read_text(encoding="utf-8").splitlines()
        section_bodies = [section_text(lines, find_section(graph, guide, key)) for key in dict.fromkeys(sections)]
    if receipts is not None:
        if len(ids) != 1 or len(sections) > 1:
            raise ValueError("Page receipts cover one guide or one required section at a time")
        guide = ids[0]
        body = section_bodies[0] if sections else remaining_reading(plan, state, graph, guide, step_id, root)
        proof = verify_page_coverage(body, receipts)
        context = receipt_context(plan, current["step"]["id"], guide, sections[0] if sections else None)
        bound = any("context" in receipt for receipt in receipts)
        if require_bound and not bound:
            raise ValueError("Context-bound page receipts are required")
        if bound and not all(receipt.get("context") == context for receipt in receipts):
            raise ValueError("Page receipts are bound to a different reading context")
        reading = {**context, "context_bound": bound, **proof}
        state = {**state, "page_reads": [*state.get("page_reads", []), reading]}
        text_bytes = proof["text_bytes"]
    elif sections:
        text_bytes = sum(len(body.encode("utf-8")) for body in section_bodies)
    else:
        # Match the offered cost for whole guides with previously credited sections.
        # A declaration without section IDs on a scoped offer still claims the whole file.
        offered = {item["id"]: item for item in available["read_now"]}
        text_bytes = 0
        for key in set(ids):
            path = root / graph["nodes"][key]["path"]
            reviewed = offered[key].get("reviewed_sections")
            if reviewed:
                text_bytes += len(unread_text(path.read_text(encoding="utf-8"), reviewed).encode("utf-8"))
            else:
                text_bytes += path.stat().st_size
    event = {"step": current["step"]["id"], "resources": list(ids), "sections": list(sections),
             "basis": "page-coverage" if receipts is not None else "host-declared",
             "text_bytes": text_bytes, "source_bytes": sum((root / path).stat().st_size for path in set(sources))}
    state = {**state, "reading_log": [*state.get("reading_log", []), event]}
    if sections:
        records = state.get("section_reads", {})
        stamps = {key: find_section(graph, guide, key)["fingerprint"] for key in sections}
        return {**state, "section_reads": {**records, guide: {**records.get(guide, {}), **stamps}}}
    result = {**state,"loaded":list(dict.fromkeys([*state["loaded"],*ids]))}
    if accompanying:
        result["source_reads"] = {**state.get("source_reads", {}), **accompanying}
    return result


def replan(old,state,raw,graph,root=ROOT):
    validate_state(old,state)
    fresh=make_plan(raw,graph,root)
    a=dict(old["task"]);b=dict(fresh["task"])
    for item in (a,b):item.pop("selected",None);item.pop("observed",None);item.pop("declined",None)
    new=initial_state(fresh)
    if "reading_target" in state:
        new["reading_target"] = state["reading_target"]
    if old["graph_revision"]==fresh["graph_revision"] and old.get("workflow_revision")==fresh["workflow_revision"]:
        validate_state(old,state,graph)
        if old["plan_id"] == fresh["plan_id"]:
            return {"plan": fresh, "state": state, "invalidated": []}
        if a==b:
            new["loaded"]=state["loaded"][:]
            new["section_reads"]=state.get("section_reads", {}).copy()
            new["source_reads"]=state.get("source_reads", {}).copy()
            new["page_reads"]=state.get("page_reads", [])[:]
            new["reading_log"]=state.get("reading_log", [])[:]
            if "investigate" in state["completed"]:new["completed"]["investigate"]=state["completed"]["investigate"]
        elif all(old["task"].get(k)==fresh["task"].get(k) for k in set(old["task"])|set(fresh["task"]) if k not in {"work_modules","work_links"}):
            # Only workflow composition changed. Preserve equal, still-ready work
            # contracts, not implementation or downstream certification.
            new["loaded"]=state["loaded"][:]
            new["section_reads"]=state.get("section_reads", {}).copy()
            new["source_reads"]=state.get("source_reads", {}).copy()
            new["page_reads"]=state.get("page_reads", [])[:]
            new["reading_log"]=state.get("reading_log", [])[:]
            old_steps={s["id"]:s for s in old["steps"]}
            for s in fresh["steps"]:
                key=s["id"]
                if key in {"resources","implement","verify","refine","report"}:continue
                if old_steps.get(key)==s and key in state["completed"] and set(s["depends_on"])<=new["completed"].keys():
                    new["completed"][key]=state["completed"][key]
        validate_state(fresh,new,graph)
    return {"plan":fresh,"state":new,"invalidated":[k for k in state["completed"] if k not in new["completed"]]}
