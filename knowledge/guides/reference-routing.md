# Contextual reference routing — compatibility and manual lookup

The current runtime is `core/WORKFLOW.md` and `engine/mauforma.py`. This page preserves the legacy command and manual lookup for existing integrations. The legacy JSON catalog is generated from the canonical graph, not edited independently. Neither router is an autonomous decision maker. Use the actual task, source and rendered evidence first. The single authority remains SKILL.md, including mandatory acceptance gates. When Python is unavailable, use the [domain maps](../../maps/README.md).

## Select, read, re-evaluate

1. Identify stage (discover/design/implement/verify), intent (shape/polish/review/fidelity/fix), product mode and active framework if known. Use confirmed or observed facets as ordered `--signal` values (highest impact first); use `--exclude` for explicit negatives. Preserve the user's scope.
2. Run `python3 verification/tools/route_references.py --list` for a compact list of signal IDs, or `python3 verification/tools/route_references.py --lookup "scroll performance" --stage verify` for targeted specialist discovery, or pass a short task description via `--query`. Bilingual literal phrases are only unconfirmed hints, not semantic inference or permission. Inspect against context, especially negation and ambiguous wording; confirm locally from available evidence, not by reflexively asking the user.
3. Use `--broad` for whole-page/product work; add the actual `--framework` during implementation. For example:

```sh
python3 verification/tools/route_references.py --stage design --intent polish --mode Operate --broad --signal workspace --signal layout --query "对话页面卡片太多"
```

Read `read_now` in order (at most three new guides per batch). Lookup returns candidates, not confirmed selections; do not bypass permissions or active-stack constraints. A route can have additional `related_lookup` guides; consult them only for actual subproblems. Use `--loaded` with each real reference path already read, and rerun for material pending reads, stage changes, or newly observed problems. Do not mark a file loaded merely because it was recommended. Do not load all deferred or related guides. If the result says needs_context, inspect the actual task and source, or use the manual table. Never treat a missing hint as proof a topic is irrelevant.

4. Authorization is explicit/inherited/delegated within scope, never inferred from keywords, a product mode, or a reference. Only pass `--allow optics`, `--allow expressive-motion`, or `--allow creative-scene` if appropriate authorization exists. Ordinary CSS translucency or a normal functional transition is not gated by these specialist permissions. Blocked routes remain proposals; do not silently execute. A review intent never authorizes editing.
5. Resolve applicable `mandatory_acceptance_candidates` independently of the batch budget and preserve other hard rules from SKILL.md, even if an exclusion or absent hint would omit a candidate. The output is a reading plan, not evidence of execution. Verify through real files, actual source and browser evidence. Keep a concise task-local record of confirmed facets, read files, remaining material checks and actual evidence; no new logs in the Skill.

## Maintain the index

Edit topic nodes under `knowledge/<domain>/nodes.json` and compatibility settings in `core/architecture.json`. Generate `resources/data/reference-routing.json` with `python3 engine/mauforma.py legacy-index`. Each route has phases, a primary, related guides, bilingual aliases and optional permission/check requirements. The lookup-only list is intentionally discoverable but not automatically loaded (for general contracts and specialist lookups); keep it current. New references must be assigned to a route or deliberately designated lookup-only. Run `python3 verification/tools/route_references.py --validate` and repository unit tests. Test ambiguous, compound, narrow, denied and multi-stage tasks. These deterministic tests establish routing contracts, not real Agent compliance or design outcomes; use the independent benchmark for that.

## Positive design craft and runnable studies

Broad design includes the craft route in the existing batch budget; it is not an extra mandatory reading set for narrow fixes. Use the craft route for confirmed focal hierarchy, art direction, editorial composition or expression questions. Once actual content/task is understood, select local studies with `verification/tools/search_design_studies.py` by mode, stage and confirmed facets. A query is only a hint and never authorizes special effects. Inspect the selected design note and source; reject mismatches. Keep technique studies separate from independent product quality evidence.

Pass confirmed study facets directly to the existing router when useful: `python3 verification/tools/route_references.py --stage design --intent polish --mode Operate --broad --craft-facet shared-metrics --query "related quota"`. The optional `study_plan` returns one primary and up to two supporting local studies; `--allow`, `--study-media`, `--study-gpu` remain explicit constraints. A matching keyword alone does not select a study or expand a narrow fix. Do not load all study source by default.

The `continuity` route covers confirmed route/theme transitions, shared identity and subject handoff across design, implementation and verification. Use `--signal continuity` and `--craft-facet shared-element` for the local study. Query matches do not authorize effects. Unrelated narrow fixes need no graph.
