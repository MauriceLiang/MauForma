"""Compile the local typed knowledge network. No external service or dependencies."""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path
from sections import address_sections, validate_reading_sections

ROOT=Path(__file__).resolve().parents[1]
TYPES={"guide","topic","policy","principle","rule","method","pattern","technique","capability","reference","implementation","study","verification","repository-check","tool","catalog","template","diagnostic"}

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def legacy_projection(nodes,config):
    c=config["compatibility"];routes=[]
    for rid in c["order"]:
        n=nodes["topic."+rid];rels=n["relations"]
        route={"id":rid,"stages":n["stages"],"primary":nodes[rels["primary"][0]]["path"],
               "related":[nodes[k]["path"] for k in rels.get("related_to",[]) if nodes[k]["type"]=="guide"],
               "aliases":n["aliases"]}
        if n.get("permission"):route["permission"]=n["permission"]
        if rels.get("verified_by"):route["checks"]=[nodes[k]["path"] for k in rels["verified_by"]]
        routes.append(route)
    return {"version":c["version"],"stages":c["stages"],"routes":routes,"lookup_only":c["lookup_only"],"frameworks":c["frameworks"],"stage_defaults":c["stage_defaults"]}

def compile_graph(root=ROOT,check_compatibility=True, *, guide_lines=None):
    resolved_root = root.resolve()
    config=read(root/"core/architecture.json")
    nodes={}
    sources=sorted((root/"knowledge").glob("*/nodes.json"))
    if not sources:
        raise ValueError("No knowledge nodes")
    for source in sources:
        record=read(source)
        if record.get("schema")!=1:
            raise ValueError("Unknown node schema: "+str(source))
        for n in record["nodes"]:
            key=n["id"]
            if not re.fullmatch(r"[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)+",key) or key in nodes:
                raise ValueError("Invalid or duplicate node ID: "+key)
            if n["type"] not in TYPES or n["domain"]!=source.parent.name or not n.get("title") or not n.get("maturity"):
                raise ValueError("Invalid node metadata: "+key)
            if n.get("permission") and n["permission"] not in config["permissions"]:
                raise ValueError("Unknown permission: "+key)
            if set(n.get("frameworks",[]))-set(config["frameworks"]):
                raise ValueError("Unknown framework: "+key)
            if n["type"] in {"guide","reference","implementation","study","verification","repository-check","tool","catalog","template","diagnostic"} and not n.get("path"):
                raise ValueError("Missing resource path: "+key)
            if "section_aliases" in n and (n["type"] != "guide" or not isinstance(n["section_aliases"], dict)):
                raise ValueError("Section aliases belong to guide nodes: " + key)
            if n.get("path"):
                p=root/n["path"]
                if not p.resolve().is_relative_to(resolved_root) or not p.is_file():
                    raise ValueError("Missing/unsafe resource: "+n["path"])
            for relpath in n.get("source_files",[]):
                p=root/relpath
                if not p.resolve().is_relative_to(resolved_root) or not p.is_file():raise ValueError("Missing/unsafe source file: "+relpath)
            if n["type"] in {"policy","principle","rule"} and n.get("scope") not in {"global","ui","broad","conditional","capability"}:
                raise ValueError("Invalid activation scope: "+key)
            nodes[key]=n
    edges=[]
    backlinks={key:[] for key in nodes}
    allowed=set(config["relationTypes"])
    for key,n in nodes.items():
        for rel,targets in n.get("relations",{}).items():
            if rel not in allowed or not isinstance(targets,list) or len(set(targets))!=len(targets):
                raise ValueError("Invalid relation: "+key+" "+rel)
            for target in targets:
                if target not in nodes or target==key:
                    raise ValueError("Broken/self link: "+key+" -> "+target)
                kind=nodes[target]["type"]
                expected={"primary":{"guide"},"implemented_by":{"implementation"},"demonstrated_by":{"study"},"verified_by":{"verification","repository-check","guide"},"applies_to":{"rule","principle","policy"}}.get(rel)
                if expected and kind not in expected:
                    raise ValueError("Wrong target type: "+key+" "+rel+" "+target)
                e={"source":key,"relation":rel,"target":target}
                edges.append(e);backlinks[target].append(e)
        if n["type"]=="topic" and len(n.get("relations",{}).get("primary",[]))!=1:
            raise ValueError("Topic requires one primary guide: "+key)
        if n["type"] in {"policy","principle","rule"}:
            for cap in n.get("capabilities",[]):
                if cap not in nodes or nodes[cap]["type"]!="capability":
                    raise ValueError("Unknown activation capability: "+key)
            if any("topic."+s not in nodes for s in n.get("signals",[])):
                raise ValueError("Unknown activation signal: "+key)
    visiting=set();done=set()
    def visit(key):
        if key in visiting:
            raise ValueError("Cyclic prerequisites: "+key)
        if key in done:return
        visiting.add(key)
        for rel in ("requires","specializes"):
            for target in nodes[key].get("relations",{}).get(rel,[]):visit(target)
        visiting.remove(key);done.add(key)
    for key in nodes:visit(key)
    actual={p.relative_to(root).as_posix() for p in (root/"knowledge/guides").rglob("*.md")}
    linked={n["path"] for n in nodes.values() if n["type"]=="guide"}
    if actual!=linked:
        raise ValueError("Guide coverage differs: "+str(sorted(actual^linked)))
    # The old catalog is a generated compatibility view, never a second authoring source.
    projection=legacy_projection(nodes,config)
    if check_compatibility and read(root/config["legacyCatalog"])!=projection:
        raise ValueError("Legacy compatibility index stale; regenerate with legacy-index")
    # Extract actual headings and ordinary local links; citations do not imply authority.
    guides={n["path"]:key for key,n in nodes.items() if n["type"]=="guide"}
    sections={};document_links=[]
    guide_digests = {}
    for path,key in sorted(guides.items()):
        # Derive searchable sections and the revision from the same file snapshot.
        content = (root / path).read_bytes()
        guide_digests[path] = hashlib.sha256(content).hexdigest()
        lines = content.decode("utf-8").splitlines()
        if guide_lines is not None:
            guide_lines[key] = lines
        headings=[];fence=None
        for i,line in enumerate(lines,1):
            marker=re.match(r"^\s{0,3}(`{3,}|~{3,})",line)
            if marker:
                token=marker.group(1)
                if fence is None:fence=token
                elif token[0]==fence[0] and len(token)>=len(fence):fence=None
                continue
            if fence:continue
            head=re.match(r"^(#{1,6})\s+(.+?)\s*$",line)
            if head:headings.append({"title":head[2],"level":len(head[1]),"start":i})
            for target in re.findall(r"\]\(([^)\s]+)\)",line):
                target=target.split("#",1)[0]
                if not target or "://" in target or target.startswith(("mailto:","/")):continue
                p = ((root / path).parent / target).resolve()
                if not p.is_relative_to(resolved_root):continue
                relative=p.relative_to(resolved_root).as_posix()
                if relative in guides and guides[relative]!=key:
                    document_links.append({"source":key,"relation":"links_to","target":guides[relative],"line":i})
        address_sections(headings, lines)
        by_id = {section["id"]: section for section in headings}
        for section_id, aliases in nodes[key].get("section_aliases", {}).items():
            if (section_id not in by_id or not isinstance(aliases, list) or not aliases
                    or any(not isinstance(alias, str) or not alias.strip() for alias in aliases)
                    or len({normalized(alias) for alias in aliases}) != len(aliases)):
                raise ValueError(f"Invalid search aliases for {key} / {section_id}")
            by_id[section_id]["aliases"] = aliases
        sections[key]=headings
    validate_reading_sections(nodes, sections)
    concepts_path = root / "core/retrieval-concepts.json"
    concepts = {}
    if concepts_path.is_file():
        catalog = read(concepts_path)
        if catalog.get("schema") != 1 or not isinstance(catalog.get("concepts"), dict):
            raise ValueError("Invalid retrieval concept catalog")
        concepts = catalog["concepts"]
        for name, concept in concepts.items():
            if not isinstance(concept, dict):
                raise ValueError("Invalid retrieval concept: " + name)
            targets = concept.get("guides")
            cues = concept.get("cues")
            if (not isinstance(targets, list) or not targets or not all(isinstance(k, str) for k in targets)
                    or len(set(targets)) != len(targets) or set(targets) - sections.keys()
                    or not isinstance(cues, list) or not (cues or concept.get("terms"))
                    or any(not isinstance(group, list) or not group
                           or any(not isinstance(cue, str) or not cue.strip() for cue in group) for group in cues)):
                raise ValueError("Invalid retrieval concept: " + name)
    topics = read(root / "core/guide-topics.json")
    if not isinstance(topics, dict) or set(topics) != sections.keys():
        raise ValueError("Guide topics must cover the current guide set")
    for key, pairs in topics.items():
        ids = {section["id"] for section in sections[key]}
        if (not isinstance(pairs, list) or not pairs
                or any(not isinstance(pair, list) or len(pair) not in (2, 3)
                       or any(not isinstance(t, str) or not normalized(t) for t in pair)
                       or (len(pair) == 3 and pair[2] not in ids)
                       for pair in pairs)):
            raise ValueError("Invalid guide topic pair: " + key)
    vocabulary_by_chapter = read(root / "core/chapter-vocabulary.json")
    if not isinstance(vocabulary_by_chapter, dict):
        raise ValueError("Invalid chapter vocabulary")
    for key, entries in vocabulary_by_chapter.items():
        ids = {item["id"] for item in sections.get(key, []) if item["level"] > 1}
        if (not isinstance(entries, dict) or not entries or entries.keys() - ids
                or any(not isinstance(t, str) or not normalized(t) for t in entries.values())):
            raise ValueError("Invalid chapter vocabulary: " + key)
    facets = read(root / "core/search-facets.json")
    if not isinstance(facets, dict):
        raise ValueError("Invalid search facet catalog")
    vocabulary = facets.get("vocabulary")
    profiles = facets.get("profiles")
    if facets.get("schema") != 1 or not isinstance(vocabulary, dict) or not isinstance(profiles, dict):
        raise ValueError("Invalid search facet catalog")
    for name, values in vocabulary.items():
        if (not name or not isinstance(values, list) or not values
                or any(not isinstance(v, str) or not normalized(v) for v in values)
                or len(set(map(normalized, values))) != len(values)):
            raise ValueError("Invalid facet vocabulary: " + name)
    for name, concept in concepts.items():
        purpose = concept.get("purpose", name)
        anchors = concept.get("terms", [])
        combinations = concept.get("facets", [])
        if (not isinstance(purpose, str) or not purpose.strip()
                or not isinstance(anchors, list)
                or any(not isinstance(v, str) or not normalized(v) for v in anchors)
                or len(set(map(normalized, anchors))) != len(anchors)
                or not isinstance(combinations, list)
                or any(not isinstance(pair, list) or len(pair) != 2
                       or any(not isinstance(v, str) or v not in vocabulary for v in pair)
                       or pair[0] == pair[1] for pair in combinations)):
            raise ValueError("Invalid retrieval decision: " + name)
    # Give every responsibility a stable handle, including guides with no
    # literal cue. These decisions never activate from text by themselves.
    for key, pairs in topics.items():
        handle = "read-" + key.removeprefix("guide.")
        if handle in concepts:
            raise ValueError("Reserved retrieval decision: " + handle)
        concepts[handle] = {"guides": [key], "cues": [], "manual": True,
                            "purpose": " / ".join(pair[0] for pair in pairs)}
    for key, profile in profiles.items():
        if (key not in sections or not isinstance(profile, dict) or set(profile) - {"primary", "context", "requires_context"}
                or not isinstance(profile.get("primary"), list) or not profile["primary"]
                or not isinstance(profile.get("context"), list)
                or not isinstance(profile.get("requires_context", False), bool)
                or (profile.get("requires_context") and not profile["context"])):
            raise ValueError("Invalid guide facet profile: " + key)
        names = profile["primary"] + profile["context"]
        if any(not isinstance(n, str) or n not in vocabulary for n in names) or len(set(names)) != len(names):
            raise ValueError("Unknown or repeated facet in " + key)
    for e in document_links:backlinks[e["target"]].append(e)
    source_paths={p for n in nodes.values() for p in ([n["path"]] if n.get("path") else [])+n.get("source_files",[])}
    fingerprints = {p: guide_digests[p] if p in guide_digests else hashlib.sha256((root/p).read_bytes()).hexdigest()
                    for p in sorted(source_paths)}
    payload={"schema":1,"nodes":nodes,"relations":edges,"document_links":document_links,"sections":sections,"backlinks":backlinks,"resource_digests":fingerprints,"legacy_projection":projection,"retrieval_concepts":concepts,"search_facets":facets,"guide_topics":topics,"chapter_vocabulary":vocabulary_by_chapter}
    payload["revision"]=hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    return payload

def incompatibilities(node,task):
    reasons=[]
    if node.get("permission") and node["permission"] not in task["permissions"]:
        reasons.append("authorization:"+node["permission"])
    if node.get("frameworks") and task.get("framework") not in node["frameworks"]:
        reasons.append("framework")
    if node.get("modes") and task.get("mode") not in node["modes"]:
        reasons.append("product-mode")
    if node.get("requiresGpu") and not task.get("gpu",False):
        reasons.append("gpu")
    if set(node.get("requiresMedia",[]))-set(task.get("media",[])):
        reasons.append("media")
    if node.get("maturity")=="deprecated":reasons.append("deprecated")
    return reasons

def compatible(node,task):
    return not incompatibilities(node,task)

def match(text,alias):
    a=alias.casefold()
    return bool(re.search(r"(?<![a-z0-9])"+re.escape(a)+r"(?![a-z0-9])",text)) if a.isascii() else a in text

def retrieve(graph,task):
    """Metadata only: hints never confirm scope, permission or selection."""
    nodes=graph["nodes"]
    signals=set(task["signals"]);excluded=set(task["excluded"])
    active=[];candidates=[];blocked=[];hints=[]
    chosen=set(task["selected"])|set(task["observed"])
    selected_topics={s for key in chosen if key in nodes for s in nodes[key].get("signals",[])}
    effective={s for s in signals if not nodes["topic."+s].get("permission") or s in selected_topics}
    for key,n in nodes.items():
        if n["type"]=="topic" and key[6:] not in signals|excluded:
            hits=[a for a in n.get("aliases",[]) if match(task["query"].casefold(),a)]
            if hits:hints.append({"id":key,"matches":hits})
        if n["type"]=="capability" and signals.intersection(n.get("signals",[])):
            (candidates if compatible(n,task) else blocked).append(key)
        if n["type"] not in {"policy","principle","rule"}:continue
        scope=n["scope"]
        if (scope=="global" or scope=="ui" and task["ui"] or scope=="broad" and task["broad"] or scope=="conditional" and (effective.intersection(n.get("signals",[])) or chosen.intersection(n.get("capabilities",[]))) or scope=="capability" and chosen.intersection(n.get("capabilities",[]))):
            active.append(key)
    for key in sorted(chosen):
        if key in nodes:
            for target in nodes[key].get("relations",{}).get("applies_to",[]):
                if target not in active:active.append(target)
    # A specialized requirement inherits its actual parent, never every related topic.
    for key in active:
        for target in nodes[key].get("relations",{}).get("specializes",[]):
            if target not in active:active.append(target)
    selected=task["selected"]
    declined=set(task.get("declined",[]))
    known_candidates=set(candidates)|{k for k in blocked if k.startswith("capability.")}
    if declined-known_candidates:raise ValueError("Decline only confirmed candidate capabilities")
    if declined&chosen:raise ValueError("Cannot select/observe and decline the same capability")
    unresolved=sorted(known_candidates-chosen-declined)
    for key in sorted(chosen):
        if key not in candidates:
            raise ValueError("Capability must be compatible, authorized and confirmed: "+key)
    topics=[]
    for signal in task["signals"]:
        n=nodes["topic."+signal]
        if not compatible(n,task):blocked.append(n["id"])
        elif not n.get("permission") or signal in selected_topics:topics.append(n["id"])
    obligations=[]
    repo_checks=[]
    for key in [*active,*topics,*sorted(chosen)]:
        for target in nodes[key].get("relations",{}).get("verified_by",[]):
            dest=repo_checks if nodes[target]["type"]=="repository-check" else obligations
            if target not in dest:dest.append(target)
    details=[{"id":k,"title":nodes[k]["title"],"permission":nodes[k].get("permission"),"resources":[{"id":t,"type":nodes[t]["type"],"compatible":compatible(nodes[t],task)} for rel in ("implemented_by","demonstrated_by") for t in nodes[k].get("relations",{}).get(rel,[])]} for k in candidates]
    rule_details=[{"id":k,"title":nodes[k]["title"],"scope":nodes[k]["scope"],"authority":nodes[k].get("authority"),"scope_note":nodes[k].get("scope_note"),"guides":nodes[k].get("relations",{}).get("requires",[])} for k in active]
    return {"unresolved_capabilities":unresolved,"declined":sorted(declined),"rule_details":rule_details,"candidate_details":details,"active_rules":active,"topics":topics,"candidates":candidates,"blocked":blocked,"hints":hints,"selected":selected,"observed":task["observed"],"verification":obligations,"repository_checks":repo_checks}

def node_resources(graph,task,ids,loaded=(),budget=3):
    nodes=graph["nodes"];seen=set();ordered=[];by_path=set();optional=set();blocked_required=[]
    def add(key):
        if key in seen:return
        seen.add(key);n=nodes[key]
        if not compatible(n,task):
            blocked_required.append({"id":key,"reasons":incompatibilities(n,task)})
            return
        for rel in ("requires","specializes"):
            for target in n.get("relations",{}).get(rel,[]):add(target)
        if n.get("path") and n["type"]!="repository-check" and n["path"] not in by_path:
            by_path.add(n["path"]);ordered.append(key)
        for target in n.get("relations",{}).get("primary",[]):add(target)
        for rel in ("implemented_by","demonstrated_by","related_to"):
            for target in n.get("relations",{}).get(rel,[]):
                if compatible(nodes[target],task):optional.add(target)
    for key in ids:add(key)
    loaded_paths={nodes[k].get("path") for k in loaded if k in nodes}
    pending=[key for key in ordered if key not in loaded and nodes[key]["path"] not in loaded_paths]
    describe=lambda key:{"id":key,"type":nodes[key]["type"],"title":nodes[key]["title"],"path":nodes[key].get("path"),"maturity":nodes[key]["maturity"],"source_files":nodes[key].get("source_files",[])}
    return {"blocked_required":blocked_required,"read_now":[describe(k) for k in pending[:budget]],"pending":[describe(k) for k in pending[budget:]],"optional_resources":[describe(k) for k in sorted(optional-seen)],"related_lookup":{key:nodes[key].get("relations",{}).get("related_to",[]) for key in seen if nodes[key].get("relations",{}).get("related_to")}}


def normalized(text):
    import unicodedata
    return unicodedata.normalize("NFKC",text).casefold().strip()

def terms(text):
    return re.findall(r"[a-z0-9]+|[\u3400-\u9fff]+",normalized(text))

def lexical_score(query,label):
    q=normalized(query);s=normalized(label)
    if not s or not q:return 0
    if q==s:return 160
    if match(q,s):return 105+min(len(s),40)
    if match(s,q):return 80+min(len(q),40)
    qt=set(terms(q));st=set(terms(s))
    common=qt&st
    if common:return int(40*len(common)/max(1,len(qt))+25*len(common)/max(1,len(st)))
    # Chinese compounds may have no spaces. Match substantial shared substrings,
    # never single Han characters or isolated Latin letters.
    han=re.findall(r"[\u3400-\u9fff]+",q)
    chunks={h[i:i+k] for h in han for k in (2,3,4) for i in range(len(h)-k+1)}
    hits={x for x in chunks if x in s}
    return min(38,7*len(hits)) if hits else 0

def ranked_lookup(graph,query,task,types=None,limit=12):
    if not query.strip():raise ValueError("Query required")
    nodes=graph["nodes"];hits=[]
    for key,n in nodes.items():
        if types is not None and n["type"] not in types:continue
        labels=[key,n["title"],*n.get("aliases",[]),*n.get("facets",[])]
        matches=[{"field":label,"score":lexical_score(query,label)} for label in labels]
        matches=sorted([m for m in matches if m["score"]],key=lambda m:-m["score"])
        sections=[]
        for h in graph["sections"].get(key,[]):
            score=lexical_score(query,h["title"])
            if score:sections.append({**h,"score":score})
        sections.sort(key=lambda h:(-h["score"],h["start"]))
        score=max([m["score"] for m in matches]+[max(1,h["score"]-12) for h in sections]+[0])
        if not score:continue
        reasons=incompatibilities(n,task)
        hits.append({"id":key,"type":n["type"],"title":n["title"],"path":n.get("path"),"maturity":n["maturity"],
                     "score":score,"matches":matches[:3],"sections":sections[:3],"compatible":not reasons,"blocked_reasons":reasons,
                     "permission":n.get("permission"),"source_files":n.get("source_files",[]),"selection_required":True})
    # Suitability is a hard filter in execution, not a lexical scoring bonus.
    # At equal relevance favor actual implementations and reviewed resources.
    maturity={"curated":0,"verified":1,"engineering-reference":2,"active-contract":2,"experimental":3,"deprecated":9}
    return sorted(hits,key=lambda n:(not n["compatible"],-n["score"],maturity.get(n["maturity"],4),n["id"]))[:limit]

def find_resources(graph,query,task,limit=8):
    return ranked_lookup(graph,query,task,{"implementation","reference","study","tool","catalog","template","diagnostic"},limit)

def lookup_knowledge(graph,query,task,limit=12):
    return ranked_lookup(graph,query,task,None,limit)
