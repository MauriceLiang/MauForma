"""Stable Markdown section addresses and the exact text a reader can request."""
import hashlib
import re
import unicodedata


def section_text(lines, section, direct=False):
    end = section["direct_end"] if direct else section["end"]
    return "\n".join(lines[section["start"] - 1:end]) + "\n"


def unread_text(text, reviewed):
    """Return unread spans in order, including any text before the first heading."""
    lines = text.splitlines(keepends=True)
    parts = []
    offset = 0
    for section in sorted(reviewed, key=lambda row: row["start"]):
        start = section["start"] - 1
        if start > offset:
            parts.extend(lines[offset:start])
        offset = max(offset, section["end"])
    parts.extend(lines[offset:])
    return "".join(parts)


def excerpt_page(text, token_budget, cursor=None):
    """Limit excerpt text using the UTF-8 byte upper bound for byte-level BPE."""
    if token_budget < 4:
        raise ValueError("Use a text budget of at least four to fit one UTF-8 character")
    data = text.encode("utf-8")
    fingerprint = hashlib.sha256(data).hexdigest()
    start = 0
    if cursor is not None:
        digest, _, offset = cursor.partition(":")
        if digest != fingerprint or not offset.isascii() or not offset.isdecimal():
            raise ValueError("Invalid cursor or excerpt changed")
        start = int(offset)
        if start >= len(data) or data[start] & 0xc0 == 0x80:
            raise ValueError("Cursor is outside the excerpt or splits a UTF-8 character")
    end = min(start + token_budget, len(data))
    if end < len(data):
        while data[end] & 0xc0 == 0x80:
            end -= 1
        newline = data.rfind(b"\n", start, end)
        if newline >= start + (end - start) // 2:
            end = newline + 1
    return {"text": data[start:end].decode(), "text_bytes": end - start,
            "total_text_bytes": len(data), "next_cursor": f"{fingerprint}:{end}" if end < len(data) else None,
            "receipt": {"body_sha256": fingerprint, "start": start, "end": end}}


def verify_page_coverage(body, receipts):
    """Check byte coverage against the expected body returned by this reader."""
    data = body.encode("utf-8")
    fingerprint = hashlib.sha256(data).hexdigest()
    offset = 0
    if not isinstance(receipts, list) or not receipts:
        raise ValueError("Expected a nonempty ordered list of page receipts")
    for receipt in receipts:
        if not isinstance(receipt, dict) or receipt.get("body_sha256") != fingerprint:
            raise ValueError("Page receipt does not match the required reading")
        start, end = receipt.get("start"), receipt.get("end")
        if (type(start) is not int or type(end) is not int or start != offset
                or not start <= end <= len(data) or (start == end and (data or len(receipts) != 1))
                or (end < len(data) and data[end] & 0xc0 == 0x80)):
            raise ValueError("Page receipts must describe contiguous UTF-8 coverage")
        offset = end
    if offset != len(data):
        raise ValueError("Page receipts do not cover the end of the required reading")
    return {"mode": "page-coverage", "body_sha256": fingerprint, "text_bytes": offset, "pages": len(receipts)}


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
