"""Validate canonical rule ownership and reviewed editorial-family boundaries."""
from graph import ROOT, read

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
            "scope":"canonical metadata and reviewed family boundaries; not complete semantic equivalence proof"}
