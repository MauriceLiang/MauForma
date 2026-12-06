#!/usr/bin/env python3
"""Export explicit authorized UTF-8 source files into a reproducible Markdown handoff."""
import argparse
import hashlib
from pathlib import Path
import re
import sys
ALLOWED={".html",".css",".js",".mjs",".cjs",".ts",".tsx",".jsx",".vue",".svelte",".json",".md",".svg",".yaml",".yml",".toml",".txt",".scss",".py"}
DENIED={".git","node_modules",".env",".npmrc",".netrc",".ssh",".aws","credentials","secrets","id_rsa","id_ed25519"}
def read_file(root, name):
    rel=Path(name)
    if rel.is_absolute() or ".." in rel.parts or any(p.startswith(".") or p.casefold() in DENIED or "secret" in p.casefold() or "credential" in p.casefold() for p in rel.parts):
        raise ValueError(f"Disallowed path: {name}")
    path=root/rel
    if any((root.joinpath(*rel.parts[:i])).is_symlink() for i in range(1,len(rel.parts)+1)):
        raise ValueError(f"Symlinks disallowed: {name}")
    if not path.is_file() or not path.resolve().is_relative_to(root) or path.suffix.lower() not in ALLOWED:
        raise ValueError(f"Not an allowed text source: {name}")
    if path.stat().st_size>2_000_000:raise ValueError(f"File too large: {name}")
    raw=path.read_bytes()
    if b"\x00" in raw:raise ValueError(f"Binary data: {name}")
    body=raw.decode("utf-8")
    if re.search(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:gh[pousr]_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9_-]{30,})",body):
        raise ValueError(f"Possible credential in {name}; review/redact")
    return rel.as_posix(),raw,body
def export(root, names, brief=""):
    root=Path(root).resolve()
    if not names or len(set(names))!=len(names):raise ValueError("Provide unique explicit source paths")
    rows=[read_file(root,n) for n in names]
    if sum(len(raw) for _,raw,_ in rows)>8_000_000:raise ValueError("Export exceeds 8 MB")
    result=["# Source-complete handoff (selected files only)","\nReproduce the supplied baseline before changing it. Verify dependencies, authorized assets, build, behavior and visual checkpoints. Do not invent missing services or brand facts. This export does not certify completeness or quality.","\n## Brief\n",brief or "Complete the authorized brief, target stack, run commands, load-bearing mechanism, asset manifest, and acceptance conditions before handoff.","\n## Source manifest\n"]
    for name,raw,body in rows:
        result.append(f"- `{name}` — {len(raw)} bytes; SHA-256 `{hashlib.sha256(raw).hexdigest()}`")
    for name,raw,body in rows:
        fence="`"*max(3,1+max((len(m.group()) for m in re.finditer(r"`+",body)),default=0))
        result.append(f"\n## File: {name}\n\n{fence}{Path(name).suffix[1:]}\n{body}"+("" if body.endswith("\n") else "\n")+fence)
    result.append("\n## Acceptance\n\nBuild and run the actual project. Inspect supported viewports, meaningful states, asset fallback, motion and keyboard interaction. Document unresolved work. File hashes describe original UTF-8 bytes; preserve original line endings and final newline when reconstructing.")
    return "\n".join(result)+"\n"
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",required=True,type=Path);p.add_argument("--file",action="append",required=True)
    p.add_argument("--brief",type=Path,help="Approved and reviewed UTF-8 Markdown inserted as supplied outside the source manifest")
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    try:
        root=a.root.resolve()
        if a.output.resolve() in [(root/n).resolve() for n in a.file]:raise ValueError("Output would overwrite source")
        brief=a.brief.read_text("utf-8") if a.brief else ""
        payload=export(root,a.file,brief)
        with a.output.open("x",encoding="utf-8",newline="") as f:f.write(payload)
    except (ValueError,OSError,UnicodeError) as e:
        print(str(e),file=sys.stderr);return 2
    return 0
if __name__=="__main__":raise SystemExit(main())
