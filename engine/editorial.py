"""Validate canonical rule ownership and reviewed editorial-family boundaries."""
from graph import ROOT, read

def review_inventory(graph, data, owners):
    """Expose the full review queue and preserve the exact scope of each decision."""
    rows = {
        key: {"path": node["path"], "domain": node["domain"], "families": [], "rules": [],
              "decisions": [], "changed_sections": [], "reviewed_sections": [], "status": "pending"}
        for key, node in sorted(graph["nodes"].items()) if node["type"] == "guide"
    }
    for rule, record in owners.items():
        rows[record["guide"]]["rules"].append(rule)
    for family in data["families"]:
        for entry in family["members"]:
            row = rows[entry["guide"]]
            row["families"].append(family["id"])
            row["status"] = "role-mapped"
    seen = set()
    for decision in data.get("decisions", []):
        key = decision["id"]
        if (key in seen or decision["decision"] not in {"keep", "link", "merge", "split", "revise"}
                or not decision["reason"].strip() or not decision["preserved_exception"].strip()):
            raise ValueError("Invalid editorial decision: " + key)
        seen.add(key)
        sources = decision["sources"]
        guides = {source["guide"] for source in sources}
        if len(guides) < 2 or decision["owner"] not in guides or guides - rows.keys():
            raise ValueError("Editorial comparison needs a cited owner and peer: " + key)
        for source in sources:
            guide = source["guide"]
            current = next((s for s in graph["sections"][guide] if s["id"] == source["section"]), None)
            row = rows[guide]
            if key not in row["decisions"]:
                row["decisions"].append(key)
            field = "reviewed_sections" if current and current["fingerprint"] == source["fingerprint"] else "changed_sections"
            if source["section"] not in row[field]:
                row[field].append(source["section"])
            row["status"] = "needs-recheck" if row["changed_sections"] else "sections-reviewed"
    full_reviews = set()
    for review in data.get("full_reviews", []):
        key = review["guide"]
        peers = review.get("peers", [])
        if (key not in rows or key in full_reviews or not review["scope"].strip() or not review["findings"].strip()
                or not isinstance(peers, list) or any(peer == key or peer not in rows for peer in peers)):
            raise ValueError("Invalid full-guide review: " + key)
        full_reviews.add(key)
        row = rows[key]
        row["full_review"] = review
        if graph["resource_digests"][row["path"]] != review["fingerprint"]:
            row["status"] = "needs-recheck"
        elif not row["changed_sections"]:
            row["status"] = "full-reviewed"
    return rows


def governance(graph,root=ROOT):
    nodes=graph["nodes"];owners={}
    for key,n in nodes.items():
        if n["type"] not in {"rule","policy","principle"}:continue
        guides=[x for x in n.get("relations",{}).get("requires",[]) if nodes[x]["type"]=="guide"]
        if len(guides)!=1:raise ValueError("Rule needs exactly one canonical guide owner: "+key)
        owners[key]={"guide":guides[0],"scope":n["scope"],"verification":n.get("relations",{}).get("verified_by",[])}
    data=read(root/"knowledge/editorial/families.json")
    if data.get("schema")!=1:raise ValueError("Unknown editorial family schema")
    family_ids=set()
    for family in data["families"]:
        if family["id"] in family_ids:raise ValueError("Duplicate editorial family")
        family_ids.add(family["id"]);seen=set()
        for entry in family["members"]:
            key=entry["guide"]
            if key in seen or key not in nodes or nodes[key]["type"]!="guide" or not entry["role"].strip():
                raise ValueError("Invalid editorial family guide: "+key)
            seen.add(key)
        if len(seen)<2:raise ValueError("Editorial family needs distinct guide roles")
    return {"canonical_rule_owners":owners,"reviewed_families":data["families"],
            "decisions":data.get("decisions", []),"guide_review":review_inventory(graph,data,owners),
            "scope":"canonical metadata and reviewed family boundaries; not complete semantic equivalence proof"}
