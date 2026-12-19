"""Stable chapter choices and a bounded, read-only view of their source text."""
from collections import defaultdict
from sections import section_text, excerpt_page


def chapter_catalog(graph, keys=()):
    """Index common tasks directly. Expand only the requested guides on demand."""
    topics = graph["guide_topics"]
    handles = {name: item["guides"][0] for name, item in graph["retrieval_concepts"].items()
               if item.get("manual")}
    unknown = set(keys) - handles.keys()
    if unknown:
        raise ValueError("Unknown chapter key: " + ", ".join(sorted(unknown)))
    for name in dict.fromkeys(keys or sorted(handles)):
        owner = handles[name]
        descriptions = defaultdict(list)
        for en, _, *address in topics[owner]:
            descriptions[address[0] if address else ""].append(en)
        if keys:
            # Keep exact, stable section IDs. Ordinal addresses change on edits.
            chapters = graph["sections"][owner]
            if not any(item["level"] > 1 for item in chapters):
                yield name, " / ".join(descriptions[""])
            for section in chapters:
                if section["level"] == 1:
                    continue
                sid = section["id"]
                labels = descriptions.get(sid, [section["title"]])
                yield name + "#" + sid, " / ".join(labels)
        else:
            for sid, labels in descriptions.items():
                yield name + ("#" + sid if sid else ""), " / ".join(labels)


def resolve_chapter(graph, owner, address):
    for section in graph["sections"][owner]:
        if section["id"] == address and section["level"] > 1:
            return section
    raise ValueError(f"Unknown chapter {address!r} for {owner}. Check the current chapter list.")


def reading_brief(result, graph, guide_lines, budget=4096):
    """One copy per chapter, shared byte budget, no workflow completion receipts."""
    goals = result["goals"]
    targets = {}
    for row in goals:
        if row["status"] in ("reader-selected", "located"):
            targets.setdefault((row["id"], row["section"]), []).append(row["number"])
    paths = {row["id"]: row["path"] for row in goals if "path" in row}
    sources = {}
    for owner, address in targets:
        section = next(item for item in graph["sections"][owner] if item["id"] == address)
        body = section_text(guide_lines[owner], section)
        sources[owner, address] = (section, body)
    # Allocate small chapters first. A long first chapter can then use spare
    # capacity from later chapters without changing the reader's order.
    remaining = budget
    excerpts = {}
    for pos, key in enumerate(sorted(sources, key=lambda k: len(sources[k][1].encode()))):
        body = sources[key][1]
        share = remaining // (len(sources) - pos)
        excerpts[key] = excerpt_page(body, share)["text"] if share >= 4 else ""
        remaining -= len(excerpts[key].encode())
    readings = []
    for (owner, address), numbers in targets.items():
        section, body = sources[owner, address]
        excerpt = excerpts[owner, address]
        item = {"goals": numbers, "id": owner, "section": address,
                "source": f"{paths[owner]}#L{section['start']}",
                "text": excerpt, "truncated": excerpt != body}
        if item["truncated"]:
            item["continue_with"] = ["excerpt", owner, address]
        readings.append(item)
    # Keep the user's exact spans available even if a short fragment might
    # be context. Suppress duplicate ranking metadata and unrequested chapters.
    fields = ("number", "quote", "status", "id", "section", "reasons", "ambiguous_span")
    return {"goals": [{k: row[k] for k in fields if k in row} for row in goals],
            "reading": readings, "needs_review": result["needs_review"],
            "unassigned_text": [t["text"] for t in result["unassigned_text"]],
            "excluded_effects": result["excluded_effects"],
            "chapter_options": result["chapter_options"], "selection_required": True}
