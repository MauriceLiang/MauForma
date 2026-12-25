#!/usr/bin/env python3
"""Prepare an offline visual review and map the returned ballot to study run IDs."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import secrets
import struct
import zlib

if __package__:
    from .validate_experiment import DIMENSIONS, nonempty
else:
    from validate_experiment import DIMENSIONS, nonempty


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def load(path):
    obj = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if not isinstance(obj, dict):
        raise ValueError("Expected a JSON object")
    return obj


def capture(root, raw):
    if not nonempty(raw) or Path(raw).is_absolute():
        raise ValueError("Use relative PNG paths")
    path = (root / raw).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("Missing or external capture")
    data = path.read_bytes()
    # Keep colour and transparency. Drop textual comments, EXIF and other metadata.
    png = bytearray(b"\x89PNG\r\n\x1a\n")
    if not data.startswith(png):
        raise ValueError("Expected a PNG capture")
    pos = len(png)
    size = None
    pixels = False
    while pos + 12 <= len(data):
        length, kind = struct.unpack_from(">I4s", data, pos)
        end = pos + 12 + length
        if end > len(data) or zlib.crc32(data[pos+4:end-4]) != int.from_bytes(data[end-4:end], "big"):
            raise ValueError("Corrupt PNG chunk")
        if kind == b"IHDR" and pos == 8 and length == 13:
            size = struct.unpack_from(">II", data, pos+8)
        elif not size or kind in (b"IHDR", b"acTL"):
            raise ValueError("Expected a static PNG")
        if kind in (b"IHDR", b"IDAT", b"PLTE", b"tRNS", b"sRGB", b"gAMA", b"cHRM", b"IEND"):
            png.extend(data[pos:end])
        pixels |= kind == b"IDAT"
        if kind == b"IEND":
            if length or not pixels or not all(size) or end != len(data):
                break
            return size, base64.b64encode(png).decode(), hashlib.sha256(data).hexdigest()
        pos = end
    raise ValueError("Incomplete PNG capture")


def pack(manifest, dest):
    source = load(manifest)
    states = source.get("states", ["Result"])
    runs = source.get("runs")
    if (not isinstance(states, list) or not states or not all(map(nonempty, states))
            or len(set(states)) != len(states)):
        raise ValueError("Expected distinct state labels")
    if not isinstance(runs, list) or len(runs) < 2:
        raise ValueError("Need at least two runs")
    secrets.SystemRandom().shuffle(runs)
    packet = secrets.token_hex(16)
    public = {"packet": packet, "states": states, "images": {}, "dimensions": sorted(DIMENSIONS)}
    private = {"packet": packet, "states": states, "order": {}}
    ids, sizes = set(), {}
    for n, run in enumerate(runs, 1):
        if not isinstance(run, dict) or not nonempty(run.get("id")) or run["id"] in ids:
            raise ValueError("Expected distinct run IDs")
        ids.add(run["id"])
        files = run.get("captures", [run.get("after_capture")])
        if not isinstance(files, list) or len(files) != len(states):
            raise ValueError("Need one capture for every state")
        alias = f"View {n:02}"
        images, hashes = [], []
        for state, file in zip(states, files):
            size, image, digest = capture(manifest.parent.resolve(), file)
            if sizes.setdefault(state, size) != size:
                raise ValueError(f"Mismatched capture dimensions for {state}")
            images.append(image)
            hashes.append(digest)
        public["images"][alias] = images
        private["order"][alias] = {"id": run["id"], "sha256": hashes}
    template = Path(__file__).with_name("review.html").read_text(encoding="utf-8")
    controls = Path(__file__).resolve().parents[2] / "laboratory/examples/controls.css"
    template = template.replace("/*CONTROLS*/", controls.read_text(encoding="utf-8"))
    payload = json.dumps(public, separators=(",", ":")).replace("<", r"\u003c")
    page = template.replace("/*PACKET*/null", payload)
    private["html_sha256"] = hashlib.sha256(page.encode()).hexdigest()
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    (dest / "order.json").write_text(json.dumps(private, indent=2), encoding="utf-8")
    (dest / "review.html").write_bytes(page.encode())


def decode(order, ballot):
    key, votes = load(order), load(ballot)
    if not nonempty(key.get("packet")) or key["packet"] != votes.get("packet"):
        raise ValueError("Wrong review packet")
    answers, mapping = votes.get("ratings"), key.get("order")
    if (not isinstance(answers, dict) or not isinstance(mapping, dict) or len(mapping) < 2
            or answers.keys() != mapping.keys()):
        raise ValueError("Expected one rating per view")
    ratings = []
    for alias, run in mapping.items():
        dims = answers[alias]
        if not isinstance(dims, dict) or dims.keys() != DIMENSIONS:
            raise ValueError("Expected all eight dimensions")
        for row in dims.values():
            if (not isinstance(row, dict) or type(row.get("score")) is not int
                    or not 0 <= row["score"] <= 4 or not nonempty(row.get("evidence"))):
                raise ValueError("Provide a score from 0 to 4 and evidence for each dimension")
        ratings.append({"run_id": run["id"], "dimensions": dims})
    return {"ratings": ratings}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="command", required=True)
    make = cmds.add_parser("pack")
    make.add_argument("manifest", type=Path)
    make.add_argument("destination", type=Path)
    read = cmds.add_parser("decode")
    read.add_argument("order", type=Path)
    read.add_argument("ballot", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "pack":
            pack(args.manifest, args.destination)
        else:
            print(json.dumps(decode(args.order, args.ballot), indent=2, ensure_ascii=False))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
