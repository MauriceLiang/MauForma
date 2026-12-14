---
name: mauforma
description: Design, implement, refine or review Web UI and frontend interactions. Use for new products, page redesigns, component fixes, responsive layouts and motion across Web frameworks.
---

# MauForma

## Scope, authority and language

This file is the single active Agent entrypoint. Resolve paths here. Use available tools. Respect explicit requirements, then confirmed design, working contracts and Skill guidance in that order. Review alone never authorizes edits. Preserve brand, data, locale and accessibility. Reply in the user's requested language. English guidance does not authorize translating UI. Distinguish confirmed / inherited / delegated / proposed / unresolved choices. For conflicts see [semantic boundaries](knowledge/guides/semantic-boundaries.en.md).

## Execution process

Identify the user's outcome, inspect the real source and search the relevant topic. When resuming, check saved changes against current files first. Choose the smallest sufficient path.

- **Direct** — Trace a bounded defect to its owner, fix it there and check the affected state. Skip planning files.
- **Focused** — For a component or feature, trace entry, state owner, outcome and recovery. Open the relevant guide at the decision in question.
- **Design** — For a new or reshaped page, use [design decisions](core/DESIGN.md). Choose Operate / Read / Persuade / Experience by the dominant task. Compare materially different arrangements of real content, pick one and build it. Keep durable choices in the project's existing record or `design-system/MASTER.md` when useful.
- **Review** — Lead with observed impact, location and smallest repair. Separate hypotheses from findings.
- **Research** — Only on explicit request. Keep [benchmarks](knowledge/guides/real-project-benchmark.md), alternate builds and scoring out of ordinary delivery.

Implement one usable path through real data before repeating patterns. Preserve public contracts and user input. Handle relevant empty, pending, error and retry states. Never invent successful operations. Component Library First — reuse accessible controls from the current stack. Keep dependencies within delegated implementation scope and respect licenses. See [component ownership](knowledge/guides/component-library-first-gate.md).

## Efficient on-demand reference routing

For a clear fix, use [maps](maps/README.md) or `python3 engine/mauforma.py search-sections "request" --focus` from this Skill root. Stop looking up guidance once you can implement and check the change. A loading budget never waives required checks.

For indirect or compound work, identify each observable outcome and the behavior to preserve. Read `python3 engine/mauforma.py decisions --chapters` once. Choose the most specific actionable entry for each outcome. Prefer an exact chapter. Expand broad or overlapping choices with `decisions --chapters KEY` before choosing. Route by the behavior that changes, including its failure or recovery condition. Ignore background and refused effects.

Run `search-sections "original request" --focus --brief` with one `--goal KEY "exact phrase"` per outcome. Copy the whole key including any `#` suffix. Quote the shortest unambiguous source span. Reuse guides. Use `?` only when no guide helps. Prioritize one primary guide and up to two supporting guides. Carry deferred goals forward.

For indirect, translated or compound goals, add `--cue N "trigger object expected behavior"` in the same call. Paraphrase in a few English guide terms. Number goals from 1. Compare up to three at once.

Find the concrete action each passage supports. Check leftover constraints. Keep useful guidance even if it covers only part of the goal. For missing details, inspect one alternative or adjacent chapter. Replace a choice only for stronger support. Mark residual gaps with `--partial N` when rereading. When a guide runs out, [trace the missing rule](core/WORKFLOW.md#resolve-a-knowledge-gap) from the request through project state to one observable check. Continue independent work. A match grants no permission. Apply guidance at the owner and verify each requested state.

See [workflow](core/WORKFLOW.md) for optional plans and recovery. Save progress before expanding scope. When blocked, name the next action. Avoid retries without new evidence.

### Opt-in tools

- For transitions, preserve identity, focus and `prefers-reduced-motion`. See [motion](knowledge/guides/motion-craft-and-continuity.md), [continuity](knowledge/guides/spatial-motion-continuity.md) and [evidence](knowledge/guides/motion-rehearsal-and-evidence.md). When expressive motion is authorized, proactively propose a [signature gesture](knowledge/guides/expressive-motion-vocabulary.md) or [scroll scene](knowledge/guides/scroll-scene-design.md) grounded in the subject.
- Use [optical liquid glass](knowledge/guides/liquid-glass-optics.md) only when explicitly requested or inherited from a confirmed design brief, or specifically authorized within delegation. Ensure readable fallback. See [Glisse controls](knowledge/guides/glisse-component-reference.md).

## Acceptance and escalation

Inspect the actual rendered DOM and affected states using the [browser protocol](knowledge/guides/browser-qa-protocol.md). Check keyboard, pointer, open controls, responsive widths, actual target languages and 200% text. Use [targeted checks and critique](core/REVIEW.md).

- Gate S0 — Reject newly added or retained decorative side rails attached to a surface, including selected states. Preserve focus and data graphics. See [edges](knowledge/guides/surface-edge-accent-gate.md).
- Mandatory style-agnostic title-prefix check (Gate H-Base / H0 and Gate H-S) — Inspect existing and new [PageHeader](knowledge/guides/page-header-antipatterns.md), pre-H1 and eyebrow roles at every level. Decide [keep / merge / move / split / delete](knowledge/guides/title-prefix-role-gate.md). Use self-sufficient headings and do not retain redundant prefixes. Keep only necessary distinct information with placement evidence. Use `validate_title_prefix_review.mjs`.
- Gate LO — Reflow collisions, clipping and inaccessible scroll ends. Preserve meaningful content.

Report VERIFIED only for supported product outcomes. Distinguish STATIC CHECK, DEMO ONLY, CAPTURED_FOR_REVIEW, NOT TESTED and BLOCKED. If tests are deferred, deliver the edits and leave verification open.

Source acknowledgements are in ACKNOWLEDGMENTS.md. See [README.zh-CN.md](README.zh-CN.md).
