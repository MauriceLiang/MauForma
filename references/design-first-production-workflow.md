# Design-first production workflow

The entrypoint is the five-stage loop. This guide is an implementation playbook, not another collection of pass/fail rules. Use only when the task is broad design or polish. Preserve approved product scope and behavior. If the task is a review, stop at actionable design decisions without editing.

## 1. Product and baseline
Read the actual route, shared layout, data shape, used components, styles and project constraints. Capture the whole rendered viewport and relevant states. Observe what the user can do, how many steps and how much space it takes. Identify the highest-impact problem. For recurring defects check the loaded skill version and source, not just remote rules.

## 2. Make a design that can be built
First run the information-necessity removal test in `semantic-copy-hygiene.md`: compare active global/local navigation, titles, introductory copy, duplicate actions and actual content. Remove redundant visual header groups (including wrapper space), preserve distinct content titles, necessary notice clauses and accessible orientation. Do not build a title/description block by default. Check compact/collapsed navigation and direct entry before choosing a headerless composition.

Build the content map and an open/weak-shell composition with actual values, primary focal object, shared axes and semantic grouping before selecting painted containers. For container-dominated broad work render a genuinely recomposed alternative and compare matched actual captures before choosing; a paint-off diagnostic alone is insufficient. Retain justified independent shells and necessary interaction boundaries. Choose task-driven layout archetypes before components (`layout-archetype-selection.md`). Compare a different structure, e.g. shared metrics versus a KPI card grid or a list versus framed records. Decide which independent content units actually need visible shells. Keep primary operations accessible and defer secondary detail only when it helps the task.

For every meaningful local region apply `recursive-composition.md`: identify owner and subject, group real data, choose semantic gaps, and only then decide which visual boundaries and controls are necessary. Compare an open alternative before adding frames or separators; preserve real interaction and data meaning.

Map the actual product capabilities, work object, cross-region action/notice scopes and composite controls using product-experience-integration.md. Compare credible experience arrangements before skin; learn transferable patterns from relevant authorized sources when available.

Choose an interaction pattern and compare key task traces using interaction-archetype-selection.md; preserve legitimate confirmation/recovery and adapt on supported devices. Use contextual-visual-language.md to choose coherent shape, type, color and material roles without imposing a minimalist or glass skin.

Apply [advanced design craft](advanced-design-craft.md): compare actual content-led compositions, choose a meaningful visual expression (or deliberate quiet craft), then search the original study catalog by confirmed content/task. Read a relevant running example and its design rationale where available, record the specific transfer/rejection and build within the existing stack. Do not stop at abstract guidance or copy a complete external layout.

Produce a short design decision, with a region sketch or measured layout description and an actual component strategy. Choose what deserves space, what is supporting, what belongs in detail or a secondary state. Compare an open/compact structure with the current one when appropriate. Use a real, authorized reference from the same product mode if available; extract specific hierarchy, proportions and interaction decisions. Do not imitate visual assets or invent product data. For an existing UI, explicitly choose retain, restructure or replace for major regions. A decision must change the implementation when a material defect exists.

For broad multi-view work with meaningful navigation, map actual route/object/theme relationships before implementing motion using [spatial motion continuity](spatial-motion-continuity.md). Choose shared, persistent, handoff or instant by semantic identity under existing motion authorization; verify actual route/history and focus independently of effects.

## 3. Establish working components
Inspect real imports and wrappers. For each high-risk control family, identify its actual source owner and intended component, not just the installed package. Prefer the existing compatible accessible library. Build one actual vertical slice of a field, selection popup and action before repeating it across pages. Confirm the popup, keyboard and application data behavior; retain intentional native UI only with specific need. Shared semantic tokens govern the visible component and its overlays. Avoid package bloat and conflicting libraries. Use the actual project APIs; no copied fictitious imports.

## 4. Implement the design
Change layout structure, CSS and component call sites as needed; do not treat broad redesign as merely a color/radius patch. Use real content and state handling. Keep functional contracts, route parameters, focus, keyboard, safety copy, responsive layout and motion policy intact. Prefer small shared abstractions over arbitrary per-page overrides. Run the actual build and tests.

## 5. Iterate on the result
Capture matched real before/after viewport and states, plus meaningful local region crops. Inspect both page and component composition; a whole-page pass does not excuse a cluttered sidebar. Independently inspect visual priority, layout, typography, spacing, shapes, controls, clarity and actual interaction; identify the largest residual defect. Repair and recapture; repeat as necessary within scope. Run applicable existing audit scripts and close candidates. If no real browser is available, report STATIC CHECK or NOT TESTED, never claim real visual success. Do not treat a successful scan as an attractive page. A manual or generated sample without actual application integration is not completion.

Keep concise evidence in the target workspace: baseline, design decisions, actual changed sources, component mapping, build/test results, before/after/iteration screenshots and remaining risks. See real-project-benchmark.md for measuring the skill itself.