#!/usr/bin/env python3
"""Check optional liquid-glass knowledge integration, not browser optical fidelity."""
from __future__ import annotations

from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
FILES = (
    "SKILL.md",
    "README.md",
    "knowledge/guides/liquid-glass-optics.md",
    "knowledge/guides/visual-tech-selection-12.md",
    "knowledge/guides/visual-qa.md",
    "laboratory/examples/glisse-showcase/src.jsx",
    "laboratory/examples/glisse-showcase/OpticalCalibration.jsx",
    "knowledge/guides/glisse-component-reference.md",
    "resources/vendor/glisse/src/internal/optics.ts",
    "resources/data/visual-tech-catalog.json",
    "tests/glisse_showcase_browser_smoke.mjs",
)
ROUTES = ("SKILL.md", "README.md", "knowledge/guides/visual-tech-selection-12.md", "knowledge/guides/visual-qa.md")
LAYER_MARKERS = ("Transmission", "Refraction", "Specular", "Elevation")
TECH_MARKERS = (
    "feDisplacementMap", "xChannelSelector", "yChannelSelector", "in2",
    "Canvas", "backdrop-filter", "scale", "WebGL", "prefers-reduced-motion",
    "fallback", "NOT TESTED",
)


def validate_repository(root: Path = ROOT) -> list[str]:
    issues = []
    contents = {}
    for item in FILES:
        file = root / item
        if not file.is_file():
            issues.append(f"Missing liquid glass resource: {item}")
            continue
        contents[item] = file.read_text("utf-8")
    if issues:
        return issues
    for route in ROUTES:
        if "knowledge/guides/liquid-glass-optics.md" not in contents[route]:
            issues.append(f"{route}: optional optics guide is not discoverable")
    skill = contents["SKILL.md"]
    if "explicitly requested or inherited from a confirmed design brief" not in skill.casefold() or "optional" not in skill.casefold():
        issues.append("Core skill must not turn liquid glass into a mandatory global skin")
    guide = contents["knowledge/guides/liquid-glass-optics.md"]
    for item in LAYER_MARKERS + TECH_MARKERS:
        if item not in guide:
            issues.append(f"Optics guide missing concept: {item}")
    for item in ("Safari", "Firefox", "Chromium", "Glisse", "ordinary"):
        if item not in guide:
            issues.append(f"Optics guide missing compatibility or selection clue: {item}")
    lab = contents["laboratory/examples/glisse-showcase/OpticalCalibration.jsx"]
    for item in ('from "glisse"', "data-glisse-backdrop", "data-glisse-refraction", "reference-glass"):
        if item not in lab:
            issues.append(f"Optical showcase missing actual engine or control: {item}")
    if "<OpticalCalibration" not in contents["laboratory/examples/glisse-showcase/src.jsx"]:
        issues.append("Optical calibration is not mounted in the catalog")
    for name in ("resources/data/liquid-glass-layer-lab.html", "tests/liquid_glass_browser_smoke.mjs"):
        if (root / name).exists():
            issues.append(f"Retired plastic-glass implementation remains: {name}")
    try:
        data = json.loads(contents["resources/data/visual-tech-catalog.json"])
        tools = data["tools"]
        if len(tools) != 12:
            issues.append("Do not add a new animation library for optional glass; 12-tool catalog changed")
        native = next(x for x in tools if x["id"] == "svg-filter")
        if not all(t in native["keywords"] for t in ("液态玻璃", "liquid glass", "feDisplacementMap")):
            issues.append("SVG Filter catalog does not discover liquid glass prompts")
        if not any("液态玻璃" in x["goal"] for x in data["scenarios"]):
            issues.append("Visual technology scenarios cannot route liquid-glass user goals")
    except (ValueError, StopIteration, KeyError, TypeError) as exc:
        issues.append(f"Invalid visual-tech catalog integration: {exc}")
    # These tests do not assert actual pixel distortion; that remains browser/device-specific QA.
    return issues


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--repository", action="store_true")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    if not args.repository:
        p.error("Use --repository to validate static Skill integration")
    issues = validate_repository()
    if args.json:
        print(json.dumps({"passed": not issues, "issues": issues,
                          "scope": "documentation, actual engine routing and removal contract only"}, ensure_ascii=False, indent=2))
    else:
        for err in issues:
            print("ERROR:", err)
        print("Liquid glass Skill integration:", "PASS" if not issues else "FAIL")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
