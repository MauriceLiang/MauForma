---
name: mauforma
description: Framework-agnostic Web UI/UX design and frontend engineering. Make and implement a coherent product-specific design, integrate real accessible components, and iterate on rendered pages. Supports Vue/Nuxt, React/Next, Svelte/SvelteKit, Angular, Solid, Astro and Web platforms.
---

# MauForma — Design first, implement, iterate

## 1. Scope, authority and language

Design actual Web UI, not a fixed theme or component framework. Native SwiftUI/AppKit/Android implementation is outside scope. Explicit user requirements > confirmed design > working architecture/contracts > Skill guidance. Preserve product behavior, data, brand, accessibility, locale and scope. Use the user's requested language; English instructions do not authorize translating the UI. Test actual target languages; distinguish confirmed / inherited / delegated / proposed / unresolved. Keep project-specific evidence in its own workspace. Consult relevant B-code in `references/semantic-boundaries.en.md` for ambiguities. No new dependencies outside delegated implementation scope; respect license, SSR and runtime cost. Review alone does not authorize edits.

## Core dispatch — knowledge-first workflow

For an actionable task, inspect enough actual context to identify the task type, confirmed signals, framework, permissions and explicit exclusions. Use `python3 engine/mauforma.py search TASK.json` before choosing implementation steps; keyword matches are hints only. Then use `plan`, `init`, `next`, `read`, `complete` and `rewind` as described in `core/WORKFLOW.md`. Record task-specific JSON outside the Skill, and read only the current node's batch. Select capabilities after an actual design decision; replan explicitly when scope or selected capabilities change. Use observed capabilities for existing authorized materials during review. Do not proceed past missing prerequisite outputs or required guides. Resolve actual checks and repair or disclose blockers; the engine never certifies aesthetics or actual external actions. Review-only tasks must not edit. If Python is unavailable, apply the same workflow manually using the existing routing table and mandatory gates below. The five-stage production loop remains the design execution contract during migration.

## 2. Execution process — the five-stage production loop

**Start here, not with the rule catalog.** For broad UI creation or polish, execute all five stages in order. A narrow fix uses the applicable subset without silently redesigning unrelated features. When user delegates design decisions, make them and build; do not stop at recommendations, mockups or a checklist.

### 1 — See the real product
Inspect the active Skill path/revision, actual source/routes, package lockfile, imports, shared wrappers and tokens, current data, and actual rendered DOM. Capture the whole shell, target page, expanded controls and key states before changing an existing UI. Identify the audience, primary task, first-screen priority, approved constraints and mode: Operate / Read / Persuade / Experience. If browser access is unavailable, state that limitation; do not invent observations. Choose shape / polish / review / fidelity / fix.

### 2 — Decide the design, not just the fixes
**Information necessity first:** before arranging regions, test every inherited/new visual page title, introduction, subtitle and repeated shortcut against active navigation and actual content. If removal loses no useful orientation, task or narrative information, omit it; do not default to title + explanation. Preserve semantic headings, deep-link/mobile orientation, safety, privacy, scope and genuine help. Move unique clauses to their proper owner. See `references/semantic-copy-hygiene.md`.

**Design recursively:** apply necessity, information ownership, data grouping, subject priority and semantic gaps inside each meaningful region/component, not just the page. Use the least sufficient visual boundary: try hierarchy and spacing before dividers, frames, fill or shadow; avoid redundant stacked boundaries. Preserve necessary table/control/graph edges and data meaning. See `references/recursive-composition.md`.

**Choose layout before components:** map content, focal weight and alignment into an open composition first; compare a real alternative before painting shells. Choose open flow, list, table, master–detail, canvas, gallery, dashboard, hierarchy or narrative by task. Justify major shells individually, including large or dispersed ones. Code components need not paint boundaries. No card ban. See `references/layout-archetype-selection.md`.

**Choose interaction before widgets:** map the actual task path, frequency, risk, context and recovery; compare direct/inline actions, menus, disclosures, drawers, dialogs or pages. Adapt the task path to supported devices, not merely the grid. See `references/interaction-archetype-selection.md`.

**Creative visual language:** distinguish hard usability/functional limits from contextual shape, card, icon and density choices. Palette, gradients, translucency and static frosting are valid design tools within confirmed/inherited/delegated scope; no separate opt-in for ordinary CSS materials. Choose coherent role-based shapes, type, colors and materials; reserve stricter authorization for experimental optics and expressive motion. See `references/contextual-visual-language.md`.

**Integrate the product experience:** map real capabilities to a principal work object, contextual actions and return paths. Compare relevant mature patterns, coordinate workspace/inspector/input geometry and compound controls; consolidate cross-region notices only when scope/timing agree. See `references/product-experience-integration.md`.

Compose regions, focal subject, reading/action order, density and reflow. Use `references/advanced-design-craft.md` for broad work: choose positive composition, product-specific expression and applicable original study. Compare real alternatives; transfer principles, not brand/assets. Preserve data, warnings, navigation and behavior; choose coherent tokens.

### 3 — Build the design system and real components
Inventory actual component ownership, not just dependencies. Reuse the project's compatible accessible library or primitive stack, or select a compatible solution within authorization. For a custom-themed interactive product, replace inconsistent native Select controls with the actual accessible themed selection component when available; a lone native Select is not exempt. Keep native only for a specific legitimate need with target-platform evidence, or report a blocker. Do not simulate complex controls using div+click. Implement actual imports/wrappers and call sites, shared tokens, aligned field groups, meaningful state variants and overlay styles **before** copying them across pages. Confirm closed/open selection, keyboard/focus, value changes, form submission, long labels and disabled/error states. Installing a package or changing native CSS is not integration. Inspect the actual source-to-rendered mapping. Preserve controlled values, navigation, API contracts and approved behavior.

### 4 — Implement the whole experience
Translate the composition into real source edits. Build shared shell/regions and content structure first; then refine component sizing, typography, contrast, interaction and details. On broad polish, redesign the weak layout within scope rather than recolor it. Keep the first viewport task-focused; do not stretch empty panels or use a card per homogeneous row without need. Real data and honest loading/empty/error states only. Motion: trigger → before/during/payoff → reversal → reduced motion, with `prefers-reduced-motion` and consent. For major route/subject/theme changes map relationships via `references/spatial-motion-continuity.md`. When expressive motion is authorized, proactively propose product-specific signature motion. Never substitute synthetic demos for actual business behavior.

### 5 — Render, critique, repair, re-render
Run the real app and compare matched before/after whole-page screenshots, not just a diff or CSS. Review initial/middle/end, opened overlays, selected/hover/focus/disabled/error states, actual interactions, supported widths, locale and 200% text. Independently critique first glance, hierarchy, grid, shape, typography, action proportions and content relevance. Recheck information necessity after rendering, including navigation-hidden and deep-linked states. Inspect meaningful local regions and selected/expanded states separately; compare borderless alternatives, data grouping, optical rhythm and disclosure/link behavior, then recapture. Trace actual integrated capabilities, task outcomes, context return/recovery, composite controls and notice timing; review shape, marks, contrast and fallback. For container-dominated work, render an open/weak-shell alternative with actual content and compare matched captures. Fix high-impact defects, then **capture and review again**. If the page still looks incoherent, return to stage 2 or 3; do not stop after a single styling pass. Use the actual project build/tests and relevant browser tools. Record what was actually changed, evidence, unresolved issues and limits. For recurring defects, investigate actual active Skill, source and execution rather than adding another rule.

**Production workflow:** `references/design-first-production-workflow.md`. For real-project evaluation and independent comparison: `references/real-project-benchmark.md`.

## 3. Acceptance and escalation — non-negotiable

- **Gate S0:** No newly added or retained decorative side rail attached to any surface edge, including active/selected/hover states; reject equivalent border, pseudo-element, shadow or gradient implementations. Default no rail; meaningful external marker must have positive separation. Preserve genuine focus and data graphics. `references/surface-edge-accent-gate.md`; run `scripts/audit_surface_edges.mjs`.
- **Mandatory style-agnostic title-prefix check (all heading levels), Gate H-Base / H0 and Gate H-S:** one self-sufficient heading by default. Identify pre-H1 and other pretitle by structural role, never color or class; review inherited/new PageHeader and title groups; do not retain redundant copy. Decide keep / merge / move / split / delete. Remove redundant prefix; KEEP requires distinct lost information, necessity of above-heading placement and evidence. Preserve meaningful breadcrumbs, steps and genuine narratives in appropriate roles. `references/title-prefix-role-gate.md`, `references/page-header-antipatterns.md`; run `scripts/audit_title_prefixes.mjs` and `scripts/validate_title_prefix_review.mjs`.
- **Gate LO:** no independent text/label/control collision, clipping, unreadable layout or inaccessible scroll end; reflow instead of hiding. `references/visual-overlap-and-legibility-gate.md`; run `scripts/audit_label_collisions.mjs`, `scripts/audit_rendered_layout.mjs`.
- **Gate C4–C6 and PG:** actual component ownership and real expanded menus, same-row labels/control geometry, whole-page composition and source-to-rendered integration. Run `scripts/audit_page_design.mjs` and `scripts/validate_page_design_review.mjs` for broad work; scoped form work uses `scripts/audit_form_controls.mjs` and `scripts/validate_form_control_review.mjs`. A closed trigger cannot certify a native menu. Close page/region candidates with actual task, ownership, grouping, boundary, integrated behavior and notice evidence; preserve accessible orientation.
- Confirm actual functionality, accessible focus/keyboard, contrast, responsive reflow, and motion continuity. For important motion use `scripts/motion_rehearsal.mjs` and real playback; synthetic frames are not product tests. CAPTURED_FOR_REVIEW is not verification. No unresolved candidates or confirmed defects may be called VERIFIED. A scanner is not a designer.
- **VERIFIED** means actual applicable product evidence, not a repository CI pass. **STATIC CHECK**, **DEMO ONLY**, **NOT TESTED**, **BLOCKED** distinguish limitations. Do not fabricate evidence, declare a backend operation tested from a mock, or use a missing browser as permission to claim success. Report the limitation and next required check.

## 4. Efficient on-demand reference routing

This is the single active Agent entrypoint. Route each material stage with `scripts/route_references.py` (confirmed facets, active stack, permissions, loaded paths); see `references/reference-routing.md`. Read one primary guide plus at most two supporting guides per batch; reroute for new evidence or material pending work. Hints never authorize scope; mandatory gates override the loading budget. Use the table below if Python is unavailable. Detailed guide: `references/execution-handbook.en.md`.

| Trigger / task | Load only when relevant |
| --- | --- |
| New site, visual overhaul, design critique | `references/design-craft-loop.md`, `references/visual-critique-loop.md`; English summary in `references/execution-handbook.en.md` |
| Missing direction or unknown product content | `references/design-discovery-interview.md`, `references/product-experience-routing-gate.md`, `references/design-style-catalog.md` |
| Composition, hierarchy, generic dashboard syndrome | `references/layout-archetype-selection.md`, `references/composition-first-design.md`, `references/perceptual-hierarchy-gate.md`, `references/progressive-visual-refinement-gate.md` |
| Existing UI polish / unspecified visual issue | `references/proactive-visual-defect-discovery-gate.md`, `references/visual-critique-loop.md` |
| Existing **and new** page titles, eyebrow/overline/kicker copy | `references/title-prefix-role-gate.md` (**all title levels and content types**), `references/page-header-antipatterns.md` (**H-Base / H0**); `references/semantic-copy-hygiene.md` only if needed |
| Content density and typography | `references/page-density-and-content-priority.md`, `references/typography-hierarchy.md`, `references/semantic-copy-hygiene.md` |
| Spacing, row/column alignment, last-item scroll reachability | `references/semantic-spacing-rhythm-gate.md`, `references/spacing-regression-protection-gate.md`, `references/grid-alignment-and-viewport-safety.md` |
| Navigation, sidebar state, responsive information architecture | `references/navigation-architecture.md`, `references/sidebar-navigation-design.md`, `references/sidebar-selection-indicator-gate.md` |
| Shape, typography, gradient, ordinary glass, visual personality | `references/contextual-visual-language.md`, `references/palette-art-direction.md` |
| Product workspaces, conversation, evidence, composite controls | `references/product-experience-integration.md` |
| Interaction patterns, task paths, responsive interaction | `references/interaction-archetype-selection.md` |
| Colors, themes, product visual personality | `references/palette-art-direction.md`, `references/sidebar-color-discovery.md`, `references/design-system.md` |
| Card/Panel/Section **attached color accent bars**, new or legacy | `references/surface-edge-accent-gate.md` (**Gate S0**) |
| Local information organization, dividers, nested boundaries, detail panels | `references/recursive-composition.md` |
| Card nesting, controls, component quality | `references/surface-architecture-gate.md`, `references/control-geometry-gate.md`, `references/component-craft-gate.md` |
| Form, preferences, registration, checkout | `references/settings-form-layout-gate.md` |
| Icon selection and visual consistency | `references/icon-art-direction-gate.md` |
| Charts, comparisons, run-monitor data states | `references/chart-interior-alignment.md`, `references/comparison-page-design.md`, `references/task-center-run-monitor-design.md` |
| Motion policy, continuity and click-time frame evidence | `references/motion-consent-experience-gate.md`, `references/component-motion-choreography-gate.md`, `references/motion-craft-and-continuity.md`, `references/motion-rehearsal-and-evidence.md` |
| Named Web motion effects, signature creative combinations, premium/immersive site direction | `references/expressive-motion-vocabulary.md` (22 curated terms, existing plus new effects); for actual implementation, only the relevant `references/animation-engine-selection.md` or `references/motion-craft-and-continuity.md` |
| Scroll-led scenes, cinematic hero, parallax, frame film, path or reel | `references/scroll-scene-design.md` (only when appropriate/authorized) |
| Animation engine selection | `references/animation-engine-selection.md`, `references/animejs-motion-recipes.md` |
| **Optional** experimental optical refraction and dynamic liquid glass | `references/liquid-glass-optics.md`, `references/visual-tech-selection-12.md` — explicitly requested or inherited from a confirmed design brief, or specifically authorized within delegation; ordinary translucency/frosting is a normal visual choice |
| Authorized reference site / Design DNA | `references/design-reference-learning-gate.md`, `references/design-dna-protocol.md` |
| Figma fidelity with accessible source | `references/figma-fidelity-workflow.md`, `references/component-library-first-gate.md` |
| Component strategy, mixed native/library controls, dropdown visual drift | `references/component-consistency-and-selection-gate.md`, then `references/component-library-first-gate.md` or `references/enterprise-ui-library-guide.md` as needed |
| Interactive forms and controls: component library **first** | `references/component-library-first-gate.md`, `references/enterprise-ui-library-guide.md`, `references/component-first.md` |
| Framework architecture and migration boundaries | `references/framework-support-matrix.md` plus **only the active** `references/framework-*.md` |
| Visual, accessibility and real-browser acceptance | `references/visual-qa.md`, `references/browser-qa-protocol.md`, `references/ui-review-rubric.md` |
| Design Drift, incremental QA, variant preview, resumable work | `references/skill-gap-workflows.md` |

### Optional specialist references (index only; never load as a batch)

Discovery only; load specific tools/guides for matching issues.

- **Visual direction evidence**: `references/art-direction-critique.md`, `references/project-design-hierarchy.md`, `references/external-design-case-library.md`, `scripts/search_design_cases.py`, `scripts/validate_visual_priority.py`.
- **Container, sidebar and palette**: `references/workspace-component-refinement.md`, `references/sidebar-color-reference-cases.md`, `scripts/validate_sidebar_color_decision.py`, `assets/navigation-pattern-catalog.json`, `scripts/validate_navigation_architecture.py`.
- **Copy, density and whitespace**: `references/whitespace-and-surface-composition.md`, `scripts/audit_readability.py`, `scripts/validate_page_content_plan.py`; for real affected UI use `scripts/audit_title_prefixes.mjs` + `scripts/validate_title_prefix_review.mjs` (candidate closure, not automatic semantic judgment).
- **Rendered layouts and viewport**: `scripts/validate_layout_integrity.py`, `scripts/audit_rendered_layout.mjs`, `scripts/audit_label_collisions.mjs`.
- **Comparison and data charts**: `scripts/validate_comparison_contract.py`, `scripts/audit_comparison_ui.mjs`.
- **Run-monitor and task-center states**: `scripts/validate_task_center.py`, `assets/task-center-layout-lab.html` (synthetic demo only).

- **Art direction and original style data**: `references/aesthetic-authorship.md`, `assets/style-knowledge.json`, `references/clean-enterprise-design.md`.
- **Creative libraries and demos (not default dependencies)**: `references/creative-component-libraries.md`, `references/animejs-official-capabilities.md`, `assets/motion-gallery.html`, `assets/preview.html`.
- **Focused spacing and surface review**: `scripts/audit_panel_spacing.mjs`, `scripts/audit_spacing_rhythm.mjs`, `scripts/validate_spacing_rhythm.py`, `scripts/validate_surface_control.py`.
- **Copy and edge-accent regression**: `scripts/validate_page_header_copy.py`, `scripts/validate_surface_edge_accent.py`.
- **Icon and visual-reference review**: `scripts/validate_icon_curation.py`, `scripts/audit_icon_consistency.mjs`, `scripts/validate_design_reference.py`.
- **Motion and proactive UI gates**: `scripts/validate_component_motion.py`, `scripts/validate_motion_decision.py`, `scripts/validate_proactive_audit.py`.

### Opt-in tools

`scripts/validate_spacing_rhythm.py`, `scripts/validate_page_header_copy.py`, `scripts/validate_surface_edge_accent.py`, `scripts/search_design_knowledge.py`, `scripts/search_visual_tech.py`. Use `scripts/audit_existing_visual_defects.mjs` to inspect inherited defects and `scripts/audit_frontend.py` / `scripts/mauforma_check.py` for static risks and `scripts/browser_qa.mjs` for runtime checks. Task-scoped tools only; no global installations, crawling or hooks. Source acknowledgements are in ACKNOWLEDGMENTS.md; Chinese: README.zh-CN.md. Keep design decisions in design-system/MASTER.md. 
