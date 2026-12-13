#!/usr/bin/env python3
"""Convert previously captured Codex JSONL. This tool only reads a local file."""

import argparse
import json
from pathlib import Path


def codex_metrics(path, process_completed=True):
    """Report totals only for a completed event stream with observed usage."""
    tokens = 0
    tool_calls = 0
    complete_turn = False
    usage_available = True
    session = None
    tool_types = {"command_execution", "mcp_tool_call", "web_search", "file_change", "tool_call"}
    with path.open(encoding="utf-8", errors="replace") as stream:
        for line in stream:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict):
                continue
            kind = event.get("type")
            if kind == "thread.started":
                session = event.get("thread_id")
            if kind in {"thread.started", "turn.started", "turn.failed", "item.started", "item.completed"}:
                complete_turn = False
            if kind == "item.completed":
                item = event.get("item")
                if isinstance(item, dict) and item.get("type") in tool_types:
                    tool_calls += 1
            if kind == "turn.completed":
                complete_turn = True
                usage = event.get("usage")
                if isinstance(usage, dict) and all(type(usage.get(k)) is int and usage[k] >= 0 for k in ("input_tokens", "output_tokens")):
                    tokens += usage["input_tokens"] + usage["output_tokens"]
                else:
                    usage_available = False
    complete = process_completed and complete_turn and isinstance(session, str) and bool(session.strip())
    return {"tokens": tokens if complete and usage_available else "UNAVAILABLE",
            "tool_calls": tool_calls if complete else "UNAVAILABLE", "observed_session": session}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript", type=Path)
    parser.add_argument("--exit-code", required=True, type=int, help="Recorded process exit code")
    args = parser.parse_args()
    print(json.dumps(codex_metrics(args.transcript, process_completed=args.exit_code == 0), indent=2))
