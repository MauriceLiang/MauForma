"""Small execution views and serial checkpoints for the existing workflow."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from workflow import apply_reading_limits, initial_state, next_step


def _decision_context(state, view):
    """Keep prior decisions reachable after resource and specialist steps intervene."""
    context = {}
    for step in ("investigate", "locate", "reference", "design", "resources", "implement"):
        if step in view["inputs"] or step not in state["completed"]:
            continue
        outputs = state["completed"][step]["outputs"]
        for name, text in outputs.items():
            if name == "baseline":
                continue
            # Never truncate an instruction or a negation into a new decision.
            context[name] = text if len(text) <= 320 else {"state_path": ["completed", step, "outputs", name]}
    return context


def execution_view(plan, state, graph, step=None, *, batch=None, target=None):
    """Project a validated step without expanding the entire knowledge graph."""
    if target is None:
        target = state.get("reading_target")
    result = next_step(plan, state, graph, step)
    result = apply_reading_limits(result, state, batch_limit=batch, target=target, split_chapters=True)
    if "step" not in result:
        return result

    resources = result["resources"]
    current = result["step"]
    result["step"] = {key: value for key, value in current.items()
                      if key not in ("knowledge", "reading_sections", "supplemental_knowledge")}
    result["active_rules"] = plan["retrieval"]["active_rules"]
    result["unresolved_capabilities"] = plan["retrieval"]["unresolved_capabilities"]
    result["edit_authorized"] = plan["edit_authorized"]
    if state.get("in_progress"):
        result["in_progress_steps"] = list(state["in_progress"])
    if current["id"] in {"implement", "report"} or current["kind"] == "verification":
        result["decision_context"] = _decision_context(state, result)
    if current["kind"] == "verification":
        result["mandatory_obligations"] = plan["mandatory_obligations"]
    brief = {key: resources[key] for key in ("blocked_required", "verification_tools", "reading_budget")
             if key in resources}
    brief["pending_count"] = len(resources["pending"])
    brief["read_now"] = []
    for item in resources["read_now"]:
        row = {key: item[key] for key in ("id", "path", "source_files", "text_bytes", "source_bytes", "pending_sections")
               if key in item}
        if "required_sections" in item:
            row["required_sections"] = [part["id"] for part in item["required_sections"]]
        if item.get("reviewed_sections"):
            row["use_remaining"] = True
        brief["read_now"].append(row)
    if result.get("task_reading", {}).get("next_batch_status") == "MANDATORY_OVER_BUDGET":
        result["status"] = "paused-reading"
        brief["deferred"] = brief["read_now"]
        brief["read_now"] = []
    result["resources"] = brief
    return result


def save_state(path, previous, updated):
    """Single writer. Keep the last complete JSON file visible during replacement."""
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("Checkpoint requires a regular state file")
    _write_atomic(path, updated, previous)


def _write_atomic(path, updated, previous=None):
    temp = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                prefix=".state-", delete=False) as stream:
            temp = Path(stream.name)
            json.dump(updated, stream, ensure_ascii=False, separators=(",", ":"))
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        if previous is None:
            # Publish only a complete file, never overwrite an existing checkpoint.
            os.link(temp, path)
            return
        if json.loads(path.read_text(encoding="utf-8")) != previous:
            raise ValueError("State changed during execution. Resume with next")
        os.replace(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def open_task(plan, directory, graph, *, batch=None, target=None):
    """Start once, or resume the same confirmed task after an interruption."""
    if any(value is not None and value < 4 for value in (batch, target)):
        raise ValueError("Reading limits must be at least four bytes")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    plan_path = directory / "plan.json"
    state_path = directory / "state.json"
    if plan_path.is_symlink() or state_path.is_symlink():
        raise ValueError("Task files cannot be symbolic links")
    if not plan_path.exists():
        if state_path.exists():
            raise ValueError("State exists without its plan. Recover the original plan first")
        _write_atomic(plan_path, plan)
    if json.loads(plan_path.read_text(encoding="utf-8")) != plan:
        raise ValueError("Different task or revision. Use replan or a separate directory")
    resumed = state_path.exists()
    if not resumed:
        state = initial_state(plan)
        if target is not None:
            state["reading_target"] = target
        _write_atomic(state_path, state)
    state = json.loads(state_path.read_text(encoding="utf-8"))
    if resumed and target is not None and target != state.get("reading_target"):
        raise ValueError("Use --task-byte-target on a checkpoint update to change the saved target")
    # Prefer unfinished work to an unrelated ready sibling after interruption.
    notes = state.get("in_progress")
    active = next(reversed(notes), None) if isinstance(notes, dict) else None
    view = execution_view(plan, state, graph, active, batch=batch, target=target)
    context = {k: plan["task"][k] for k in ("query", "template", "mode")}
    return {**view, "task": context, "resumed": resumed, "plan_file": str(plan_path), "state_file": str(state_path)}
