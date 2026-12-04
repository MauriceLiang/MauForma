# Task-driven layout archetypes

Use this as the primary composition guide when creating or broadly polishing a page, or when a layout is dominated by default cards. This is a decision aid, not a component library or a mandatory site template. For a scoped fix, keep the approved architecture unless the affected task requires a structural change.

## 1. Choose the task before the container

Identify the main verb, actual data shape, object identity, number of records, scanning/comparison needs, frequency, actions, target viewport and scroll ownership. Separate the engineering component boundary from the visual surface. Reusable components can render a plain row, inline text or an open section. Do not start with Card, Bento, KPI grid or a collection of bordered boxes.

| Layout archetype | Use when | Consider instead / trade-off |
| --- | --- | --- |
| Open flow | Continuous reading, object detail, a short set of attributes or related sections | Summary list for stable attribute/value pairs; avoid excessively long prose or unstructured gaps |
| List / grouped list | Searching, scanning, selecting or working through similar records | Table when attribute comparison matters; group by shared context only if meaning is preserved |
| Table / comparison matrix | Comparing stable attributes, precise values, sorting and bulk operations | List/detail on narrow screens if needed; preserve row identity, headers and critical values |
| Master–detail | Selecting one record while retaining collection context | Single-column drill-in for narrow viewports; retain selection, back navigation and focus |
| Canvas workspace | Editing or exploring one spatial/visual object | Dock auxiliary tools or purposeful overlays around the primary object; preserve usable canvas, pan/zoom and keyboard access |
| Gallery / collection | Exploring independent media or heterogeneous previews | Open image/text groups or list if users switch to precise lookup; card semantics need not imply a painted frame |
| Modular dashboard | Monitoring independently meaningful modules, contrasting signals or customizable widgets | Shared metric strip or one dominant chart plus supporting data if the task is coherent rather than modular |
| Step / tree / timeline | Actual sequence, hierarchy or temporal relationships drive the task | Flat list if no meaningful order/hierarchy; never fabricate relations |
| Conversation / evidence-led workspace | Sequential dialogue or an answer with real contextual evidence and user input | Open transcript, independent search/result view or contextual inspector when the task warrants it; see product-experience-integration.md |
| Narrative / mixed composition | Persuasion, storytelling, immersive experiences with intentional reading order | Use real content/assets, not a generic grid; sections can vary in size and geometry |

A page may combine several archetypes, with a clear principal task. Choose an archetype for each meaningful region, not one for every product. Compare at least one materially different structure for broad work with real trade-offs; for an already approved structure, compare within its scope and explain what must remain.

## Content-driven composition — a buildable counterfactual

Before importing or choosing visual containers, produce a content map for the actual page: principal object and decision, supporting values and their shared units/context, meaningful independent objects, actions, and protected warnings or provenance. Allocate focal weight, reading order, shared alignment axes, section rhythm and responsive behavior. Component boundaries are engineering boundaries: a Metric, Chart or Section component can render directly on the parent surface.

For broad creation/polish, construct an open/weak-shell composition using actual content and the intended layout, not empty placeholder boxes. For a shell-dominated existing page, render a materially different alternative in a temporary local preview/worktree (or reversible code/state change); keep data, values, controls, scope, viewport, theme and state matched. A CSS paint-off view is a useful diagnostic but is not a finished design: recompose spacing, proportion, alignment and focal scale before choosing. Compare the actual render against the baseline, including narrow widths, text zoom and relevant open/selected states. Keep the better task-serving arrangement, even if it intentionally retains cards. Do not ship experimental changes outside scope or claim success when the browser is unavailable.

Positive composition vocabulary: a dominant value with supporting labels, aligned shared metrics, open data rows, editorial section flow, one primary chart/canvas, grouped tools, contextual inspector, selectively bounded independent object, and deliberate full-bleed narrative. Mix these where the real task warrants it. Avoid substituting empty whitespace, repeated dividers, arbitrary opacity, or invisible control boundaries for removed shells. A gallery of independent destinations, a resizable pane, a protected state or a branded scene can legitimately remain bounded. Density, material and card count are not aesthetic quotas.

For each major shell, ask what distinct comprehension, state, independent interaction or ownership would be lost in the open alternative. If nothing material is lost, prefer the open structure. Inspect large two-panel compositions, shells dispersed across wrappers, single enclosing panels, nested shells and cards with no literal Card class. A useful panel may coexist with open content. Capture the alternative and final, record content preservation and actual source changes, not only reasons. The page audit measures approximate rectangle coverage and depth as triage; it cannot decide artistic quality.

## 2. Card decision — content independence is necessary but not sufficient

A conceptual unit and its visible shell are separate choices. Decide in this order:

1. Is this an independently meaningful preview, destination, workspace module or actionable unit?
2. Does a card help the actual task more than aligned rows, a summary list, open flow, a gallery without a frame or shared metrics?
3. Is the visible surface necessary for grouping, affordance, state or task separation? Can alignment, typography, proximity and shared context do the job?
4. If a card remains, choose the fewest sufficient boundary cues. Do not automatically add a background, border, shadow and radius together. Do not make every child a card. Apply the same removal test inside the card.

A card can be appropriate for image-led browsing, heterogeneous previews, independent movable modules and explicit product/brand intent. No card quotas, bans on cards, fixed radii or mandatory borderless style. Preserve controls, hit targets, state contrast, focus, accessibility, semantic lists and chart/table edges. A whole-card link must not swallow unrelated nested actions; use real links and accessible independent controls. A list can still use restrained separators when scan accuracy needs them.

Compare actual task performance: first-screen useful content, visible record count, stable attribute alignment, discovery/selection time if measured, interaction steps, wrapping and scroll behavior. Do not claim measured usability improvement without a real test. Avoid replacing cards with gratuitous dividers or huge whitespace. Higher useful information density need not mean higher visual noise.

## 3. Prioritize and disclose

Show the main object, primary action, essential status/constraints and immediately needed data. Group supporting information by semantic owner. Use a secondary detail, disclosure or context action only when lower-frequency information would interrupt the primary task. Keep secondary actions discoverable and keyboard accessible; never defer critical safety, permissions, data scope or required warnings. Avoid hiding frequently used functionality just to create a minimal screenshot. Reuse the existing accessible component strategy; pattern selection comes before component choice, not permission to invent inaccessible widgets.

## 4. Reference-informed design

Use relevant real product patterns and public design-system guidance to reason about task and structure, not to copy a brand, screenshot, proprietary assets or CSS. Record the source and the transferable decision, plus why it applies or does not apply. When offline, use the principles below and honestly mark references not inspected in this run.

- [NN/g — Cards: UI-Component Definition](https://www.nngroup.com/articles/cards-component/): cards are compact conceptual units; compare browsing with attribute-based scanning.
- [USWDS — Card](https://designsystem.digital.gov/components/card/): cards summarize a topic; choose table, prose, button or other semantics when appropriate.
- [i.AI Design Kit — Card](https://design-kit.ai.gov.uk/components/card): clear content hierarchy and destination semantics precede card appearance; evaluate summary/task lists and tables.
- [Primer — Layout](https://primer.style/product/getting-started/foundations/layout/): coordinate page and split layout geometry around content and responsive needs.
- [NN/g — Progressive Disclosure](https://www.nngroup.com/articles/progressive-disclosure/): prioritize common options and reveal specialized options when needed.

These are references for the design reasoning above, not external implementation dependencies or instructions to adopt their visual style.

## 5. Make and verify the layout decision

During stage 2 record a concise page/region decision: task, data shape, chosen archetype, rejected alternative and trade-off, card/surface strategy, disclosure/scroll behavior. Then implement the actual structure and component call sites before styling. In broad polish, changing border-radius alone is not a structural improvement when the chosen pattern is wrong.

Use the existing whole-page review record, with a `layoutSelection` object containing `primaryPattern` (a supported name or "mixed" / "other"), `dataTaskEvidence`, `alternativeEvidence`, `surfaceStrategy`, `disclosureEvidence`, and `implementationEvidence` (actual source and matched render). Pattern names are open-flow, list, table, master-detail, canvas, gallery, dashboard, sequence-hierarchy, conversation-evidence, narrative, mixed, other. A mixed or other pattern requires specific reasoning, just like any other choice. For a narrow approved fix document the scoped decision without redesigning unrelated regions.

The regional audit inventories repeated card-like siblings including simple collections that do not match existing nested-frame heuristics. For a retained collection, document why the task favors that layout over a lower-chrome alternative and why the actual visible shells are necessary. A candidate is not automatically a defect, including galleries and independent modules. Verify selected, hover/focus, filter/sort, detail navigation, scroll and responsive reflow when applicable. Test actual content and source semantics; no automated claim that fewer cards equal better design.
