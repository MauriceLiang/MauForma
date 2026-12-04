#!/usr/bin/env python3
"""Prevent the public MauForma entrypoints from drifting into project-specific logs."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ENTRYPOINTS = (ROOT / "SKILL.md", ROOT / "README.md", ROOT / "README.zh-CN.md")

# User-owned application identifiers must never become reusable design rules.
PROJECT_NAMES = (
    "RepoVantage", "GitHubDA", "FinalRace", "LaborQA", "VocaMesh",
    "MauLink", "MauLeaf", "MauQuota", "MauPulse", "Voacfect", "Vocafect",
)
FORBIDDEN_PATH = re.compile(
    r"(?:knowledge/guides|laboratory/examples|resources/data)/[^\s\x60)\]]*repovantage", re.IGNORECASE
)
VERSION_HEADING = re.compile(r"^#{1,6}\s+(?:v\d+(?:\.\d+)+)\b", re.MULTILINE)
INCIDENT_LOG = re.compile(
    r"(?:用户|某用户)(?:最新|近期|提供|的)?[^\n]{0,30}(?:项目)?截图(?:表明|显示|揭示|说明)"
)


def validate_entrypoint(name: str, content: str) -> list[str]:
    errors: list[str] = []
    if VERSION_HEADING.search(content):
        errors.append(f"{name}: versioned headings and release logs do not belong in the Agent entrypoint")
    if INCIDENT_LOG.search(content):
        errors.append(f"{name}: incident/screenshot narration belongs outside reusable rules")
    if FORBIDDEN_PATH.search(content):
        errors.append(f"{name}: project-specific case file linked from entrypoint")
    for project in PROJECT_NAMES:
        if re.search(re.escape(project), content, re.IGNORECASE):
            errors.append(f"{name}: user project name must not appear ({project})")
    if name in ("README.md", "README.zh-CN.md"):
        # Editorial budget for a project homepage, not an instruction manual.
        # Deliberate changes require updating this policy, rather than appending
        # each implementation milestone to the public landing page.
        if len(content.splitlines()) > 110 or len(content.encode("utf-8")) > 9000:
            errors.append(f"{name}: homepage exceeds editorial budget (110 lines / 9 KB)")
        if re.search(r"^#{1,6}\s+(?:changelog|release notes|development progress|implementation progress|migration status|test results|开发进度|迭代记录|更新日志|迁移进度|测试结果|阶段性成果)(?:\b|[：:]|$)", content, re.I | re.M):
            errors.append(f"{name}: move progress, release and test-result sections out of homepage")
        if "(ACKNOWLEDGMENTS.md)" not in content:
            errors.append(f"{name}: missing consolidated credits link")
    if name == "SKILL.md":
        if len(content.splitlines()) > 230:
            errors.append(f"{name}: too many lines for a routing entrypoint")
        if len(content.encode("utf-8")) > 9000:
            errors.append(f"{name}: entrypoint exceeds 9 KB; route details through the knowledge graph")
        if not content.startswith("---\nname: mauforma\n"):
            errors.append(f"{name}: missing Agent Skill frontmatter")
        for key in ("Scope, authority and language", "Efficient on-demand reference routing", "Execution process", "Acceptance and escalation"):
            if key not in content:
                errors.append(f"{name}: missing English runtime contract section ({key})")
    return errors


def tracked_artifacts(root: Path) -> list[str]:
    """Check the Git index using the repository's own ignore rules in CI."""
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--ignored", "--exclude-per-directory=.gitignore", "-z"],
        cwd=root, capture_output=True, check=True,
    )
    return [os.fsdecode(path) for path in result.stdout.split(b"\0") if path]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tracked", action="store_true", help="also inspect the repository's Git index")
    args = parser.parse_args()
    problems: list[str] = []
    for path in ENTRYPOINTS:
        if not path.is_file():
            problems.append(f"Missing entrypoint: {path.name}")
            continue
        problems.extend(validate_entrypoint(path.name, path.read_text("utf-8")))
    if args.tracked:
        problems.extend(f"Remove ignored artifact from Git: {path}" for path in tracked_artifacts(ROOT))
    if problems:
        print("MauForma entrypoint hygiene FAILED:")
        print("\n".join(f" - {p}" for p in problems))
        return 1
    print("MauForma entrypoint hygiene PASS (not a visual or usability test)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
