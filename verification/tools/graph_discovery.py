"""Compatibility checks for discovery, not lexical anchors in the entrypoint."""
from functools import lru_cache
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"engine"))
from graph import compile_graph

@lru_cache(maxsize=8)
def _paths(root):
    graph=compile_graph(root)
    nodes=graph["nodes"]
    seen=set()
    def visit(key):
        if key in seen:return
        seen.add(key)
        for ids in nodes[key].get("relations",{}).values():
            for target in ids:visit(target)
    for key,n in nodes.items():
        if n["type"] in {"topic","policy","rule","principle","capability"}:visit(key)
    return {nodes[k]["path"] for k in seen if nodes[k].get("path")}

def discoverable(path,root=ROOT):
    """A resource must be reachable from an actual task/rule node and exist."""
    root=Path(root).resolve()
    return any(p==path or p.endswith("/"+path) for p in _paths(root))

def discovery_paths(root=ROOT):
    return sorted(_paths(Path(root).resolve()))
