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
- **Design** — For a new or reshaped page, use [design decisions](core/DESIGN.md). Choose Operate / Read / Persuade / Experience by the dominant task. Compare materially different arrangements of real content. Choose by the costly user mistake each prevents. Predict the first visible fact, next action and one observation that would overturn the choice. Let a property of the subject shape both composition and behavior. For expressive briefs, [test the still frame](knowledge/guides/art-direction-critique.md#recover-a-weak-first-impression) and [compose a memorable first action](core/DESIGN.md#when-the-brief-asks-for-a-striking-result). If it feels generic, [rework the composition, copy and first action](knowledge/guides/art-direction-critique.md#break-a-generic-layout) before styling. Build the winner. Keep durable choices in the project's existing record or `design-system/MASTER.md` when useful.
- **Review** — Lead with observed impact, location and smallest repair. Separate hypotheses from findings.
- **Research** — Only on explicit request. Keep [benchmarks](knowledge/guides/real-project-benchmark.md), alternate builds and scoring out of ordinary delivery.

For layout design and review, trace the whole page at its widest working size before polishing components. Follow [space allocation](core/DESIGN.md#allocate-space-by-task) and [whole-page checks](core/REVIEW.md#inspect-the-whole-page). For settings or mixed forms, apply [SF0](knowledge/guides/settings-form-layout-gate.md#sf0--identify-save-and-interaction-units-before-r1r2) to the actual save handlers first.

Implement one real path before repeating it. Preserve contracts, data and input through empty, pending, failure and retry. Never invent success.

Component Library First — [choose by behavior](knowledge/guides/component-library-first-gate.md#match-the-control-to-the-decision). Use one shared, themed family across routes and open overlays. Avoid browser-default chrome and hand-drawn widgets. Preserve semantics, keyboard and contrast modes. Keep dependencies within delegated implementation scope and respect licenses. [Rehearse interruption](knowledge/guides/component-motion-choreography-gate.md#move-the-result-with-the-control) on actual controls.

## Efficient on-demand reference routing

Read only what resolves the change and its checks. For known fixes go directly to the guide.

Route compound or indirect requests yourself with Focus before implementation. Identify each observable change, visual relationship, preserved state and recovery behavior. Keep a trigger with its result, but split independent actions, downstream changes and exceptions even when they share one sentence. Separate background and refusals. Infer keywords yourself.

1. For one outcome try `python3 engine/mauforma.py decisions --shortlist "original request"`. If uncertain or missing, use `decisions --focus-index`, then `decisions --focus-index CODE ...` for likely guides. For broad work cache `decisions --focus-map` once per Skill revision. Choose a concrete behavior for each outcome. Use the listed byte sizes to fit the most useful chapters in 4,096 bytes. Expand a `+` directory or an ambiguous chapter with `decisions --focus-map CODE` (omit the plus). Compare the terms for each line. Match the requested action and its visible result before the subject matter.
2. Run `search-sections "original request" --focus --brief` with one `--route CODE "exact phrase"` per outcome. Use `CODE,CODE` for complementary instructions, such as the control and the state it changes. When whole chapters compete for space, prioritize specific lines with `CODE@LINE` from the expanded map. For compound requests add `--compound`. Put the most direct code first on each route. Choose one primary guide and up to two supporting guides per batch. All batches share 4,096 bytes. Carry deferred outcomes forward. A loading budget never waives required checks. Use `?` for gaps.
3. Preserve the user’s exact values, labels and exclusions. Match the operation that implements them. For each quote follow `evidence_by_outcome` to its reading entries. Identify which instruction supports the requested behavior. Even when all lines arrived, check `review_outcomes`, `needs_review` and `unassigned_text` against the whole request. Check lines marked `supporting` separately. They can add context but cannot resolve a missing route. Resolve missing evidence before relying on it.

Omit routes only for a raw keyword lookup. For a narrow ambiguity, use `search-sections "original request" --focus --need "exact phrase" "trigger object expected behavior"`. For stable addresses or partial results see [chapter choices](core/WORKFLOW.md).

For each outcome identify the concrete instruction that guides the implementation. Check leftover words and correct unsupported choices. Preserve partial help with `--partial N` in a `--goal` brief. Use `?` where nothing applies and [trace the missing rule](core/WORKFLOW.md#resolve-a-knowledge-gap) in the project. A match grants no permission. Apply guidance at the owner and verify each requested state.

See [workflow](core/WORKFLOW.md) for optional plans and recovery. Save progress before expanding scope. When blocked, name the next action. Avoid retries without new evidence.

### Opt-in tools

- For transitions, preserve identity, focus and `prefers-reduced-motion`. For stiff or laggy motion, check input ownership, weight and timing in [motion](knowledge/guides/motion-craft-and-continuity.md), [continuity](knowledge/guides/spatial-motion-continuity.md) and [evidence](knowledge/guides/motion-rehearsal-and-evidence.md). When expressive motion is authorized, proactively propose a [signature gesture](knowledge/guides/expressive-motion-vocabulary.md) or [scroll scene](knowledge/guides/scroll-scene-design.md) grounded in the subject.
- Use [optical liquid glass](knowledge/guides/liquid-glass-optics.md) only when explicitly requested or inherited from a confirmed design brief, or specifically authorized within delegation. Ensure readable fallback. See [Glisse controls](knowledge/guides/glisse-component-reference.md).

## Acceptance and escalation

Inspect the actual rendered DOM and affected states using the [browser protocol](knowledge/guides/browser-qa-protocol.md). Check keyboard, pointer, open controls, responsive widths, actual target languages and 200% text. Use [targeted checks and critique](core/REVIEW.md). For a redesign compare the observed first glance and hardest interaction with the prediction. If they disagree, repair the cause within scope and replay the same state. Preserve what already works. A successful scan alone cannot settle this.

- Gate S0 — Reject newly added or retained decorative side rails attached to a surface, including selected states. Preserve focus and data graphics. See [edges](knowledge/guides/surface-edge-accent-gate.md).
- Mandatory style-agnostic title-prefix check (Gate H-Base / H0 and Gate H-S) — Inspect existing and new [PageHeader](knowledge/guides/page-header-antipatterns.md), pre-H1 and eyebrow roles at every level. Decide [keep / merge / move / split / delete](knowledge/guides/title-prefix-role-gate.md). Use self-sufficient headings and do not retain redundant prefixes. Keep only necessary distinct information with placement evidence. Use `validate_title_prefix_review.mjs`.
- Gate LO — Reflow collisions, clipping and inaccessible scroll ends. Preserve meaningful content.

Report VERIFIED only for supported product outcomes. Distinguish STATIC CHECK, DEMO ONLY, CAPTURED_FOR_REVIEW, NOT TESTED and BLOCKED. If tests are deferred, deliver the edits and leave verification open.

Source acknowledgements are in ACKNOWLEDGMENTS.md. See [README.zh-CN.md](README.zh-CN.md).
