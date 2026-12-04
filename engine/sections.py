"""Stable Markdown section addresses and the exact text a reader can request."""
import hashlib
import re
import unicodedata


def section_text(lines, section, direct=False):
    end = section["direct_end"] if direct else section["end"]
    return "\n".join(lines[section["start"] - 1:end]) + "\n"


def address_sections(headings, lines):
    parents = []
    used = set()
    for index, section in enumerate(headings):
        while parents and parents[-1]["level"] >= section["level"]:
            parents.pop()
        label = unicodedata.normalize("NFKC", section["title"]).casefold()
        slug = re.sub(r"[^\w]+", "-", label).strip("-") or "heading"
        parent = parents[-1] if parents else None
        prefix = parent["id"] + "/" if parent and parent["level"] > 1 else "s-"
        base = prefix + slug
        key = base
        suffix = 2
        while key in used:
            key = f"{base}-{suffix}"
            suffix += 1
        section["id"] = key
        section["legacy_id"] = f"section-{index + 1}"
        used.add(key)
        parents.append(section)
        following = headings[index + 1:]
        section["direct_end"] = following[0]["start"] - 1 if following else len(lines)
        section["end"] = next((h["start"] - 1 for h in following if h["level"] <= section["level"]), len(lines))
        section["fingerprint"] = hashlib.sha256(section_text(lines, section).encode()).hexdigest()


def find_section(graph, guide, key):
    for section in graph["sections"][guide]:
        if key in (section["id"], section["legacy_id"]):
            return section
    raise ValueError(f"Unknown section {guide} / {key}")


def validate_reading_sections(nodes, sections):
    for guide, node in nodes.items():
        if "reading_sections" not in node:
            continue
        profile = node["reading_sections"]
        available = {section["id"] for section in sections[guide]}
        if not profile["always"] or set(profile["always"]) - available:
            raise ValueError(f"Invalid common reading sections for {guide}")
        for source, ids in profile["by_source"].items():
            if (nodes.get(source, {}).get("type") != "implementation"
                    or guide not in nodes[source]["relations"].get("requires", [])
                    or not ids or set(ids) - available):
                raise ValueError(f"Invalid reading sections for {source} in {guide}")
