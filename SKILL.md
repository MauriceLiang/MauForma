---
name: mauforma
description: Framework-agnostic Web UI/UX design and frontend engineering. Make and implement a coherent product-specific design, integrate real accessible components, and iterate on rendered pages. Supports Vue/Nuxt, React/Next, Svelte/SvelteKit, Angular, Solid, Astro and Web platforms.
---

# MauForma — Design first, implement, iterate

## 1. Scope, authority and language

This is the single active Agent entrypoint. Load it through your coding agent or read it directly. Resolve paths from this file. Use the current tools and permissions. No specific host, model, extra account, API key or second session is required.

Design actual Web UI. Native SwiftUI/AppKit/Android implementation is outside scope. Explicit user requirements > confirmed design > working architecture/contracts > Skill guidance. Preserve product behavior, data, brand, accessibility, locale and scope. Use the user's requested language; English instructions do not authorize translating the UI. Test actual target languages; distinguish confirmed / inherited / delegated / proposed / unresolved. Keep project-specific evidence in its own workspace. Consult the relevant B-code in `knowledge/guides/semantic-boundaries.en.md` for ambiguities. No new dependencies outside delegated implementation scope; respect license, SSR and runtime cost. Review alone does not authorize edits.

## 2. Execution process — knowledge-first workflow

Read `core/WORKFLOW.md`. Confirm intent and scope. Inspect the active Skill revision, sources, routes, dependencies and actual rendered DOM. Search before choosing a workflow. The planner resolves required constraints and selected modules. Follow the ready step's inputs, actions, knowledge and completion requirements. Never infer permission from search hints or aesthetics from the plan.

Use the full workflow for broad work; preserve unrelated design in local work. When delegated, make decisions and build, not just recommend. Update scope or selected capabilities and replan as needed. Do not substitute fixed templates, demos or checklists for product design.

- **Investigate:** capture actual affected states and surrounding shell; identify the main user task, real data, first-screen priority and approved constraints. Classify Operate / Read / Persuade / Experience.
- **Design:** information necessity first. Remove redundant existing or new titles, eyebrow labels and introductions; preserve useful orientation and semantic headings. Compose actual content, map its ownership and visual priority, compare a credible alternative before painting boundaries. No card ban. Choose task paths before controls and role-based visual language before effects. Preserve content, context and recovery. Compare real alternatives, not just colors.
- **Resources and implementation:** Component Library First. Inventory actual components and reuse compatible accessible libraries within authority. Use actual themed Select/Menu/Checkbox/Tab etc. where appropriate; do not simulate complex controls with click-only divs. Keep native controls only for justified legitimate needs. Build shared tokens, real component states and actual source-to-rendered integration before repeating patterns. Implement real data, honest empty/loading/error states and preserve API contracts.
- **Verification and refinement:** run the target app; compare matched before/after whole-page and local captures, opened controls, real keyboard/pointer interaction, responsive widths, locale and 200% text. Check actual data/functionality, contrast, spatial rhythm, accessibility, source ownership and state recovery. For broad design, independently critique visual hierarchy, composition, component craft and expression; repair and recapture. Return to the responsible decision step when the design is weak. Never substitute a synthetic fixture for actual product evidence.

Use `knowledge/guides/design-first-production-workflow.md`. Keep enduring decisions in design-system/MASTER.md. `knowledge/guides/real-project-benchmark.md` covers optional maintainer research.

## 3. Acceptance and escalation — non-negotiable

- **Gate S0:** No newly added or retained decorative side rail attached to any surface edge, including active/selected/hover states; reject equivalent border, pseudo-element, shadow or gradient implementations. Default no rail; meaningful external marker must have positive separation. Preserve genuine focus and data graphics. `knowledge/guides/surface-edge-accent-gate.md`; run `verification/tools/audit_surface_edges.mjs` on affected UI.
- **Mandatory style-agnostic title-prefix check (all heading levels), Gate H-Base / H0 and Gate H-S:** one self-sufficient heading by default. Identify pre-H1 and other pretitle by structural role, never color or class; review inherited/new PageHeader and title groups; do not retain redundant copy. Decide keep / merge / move / split / delete. Remove redundant prefix; KEEP requires distinct lost information, necessity of above-heading placement and evidence. Preserve meaningful breadcrumbs, steps and genuine narratives in appropriate roles. `knowledge/guides/title-prefix-role-gate.md`, `knowledge/guides/page-header-antipatterns.md`; run `verification/tools/audit_title_prefixes.mjs` and `verification/tools/validate_title_prefix_review.mjs`.
- **Gate LO:** no independent text/label/control collision, clipping, unreadable layout or inaccessible scroll end; reflow instead of hiding. `knowledge/guides/visual-overlap-and-legibility-gate.md`; run `verification/tools/audit_label_collisions.mjs`, `verification/tools/audit_rendered_layout.mjs`.
- **Gate C4–C6 and PG:** actual component ownership, open controls, keyboard/focus, label/control geometry, whole-page composition and source-to-rendered integration. `knowledge/guides/component-library-first-gate.md`. For broad work use `verification/tools/audit_page_design.mjs` and `verification/tools/validate_page_design_review.mjs`; scoped form work uses `verification/tools/audit_form_controls.mjs` and `verification/tools/validate_form_control_review.mjs`. A closed trigger cannot certify a native menu. Preserve real task, ownership, grouping, integrated behavior and notice evidence.
- **Motion:** normal functional feedback may be appropriate; do not force an effect. Use `knowledge/guides/motion-craft-and-continuity.md` and `prefers-reduced-motion`; for actual transition problems verify interruption, direction, state, focus and performance with `verification/tools/motion_rehearsal.mjs` and `knowledge/guides/motion-rehearsal-and-evidence.md`. When expressive motion is authorized, proactively propose a product-specific signature motion; see `knowledge/guides/expressive-motion-vocabulary.md` and `knowledge/guides/scroll-scene-design.md`. For shared identity use `knowledge/guides/spatial-motion-continuity.md`.
- **Optional optical liquid glass:** only when explicitly requested or inherited from a confirmed design brief, or specifically authorized within delegation. Ordinary translucency/frosting remains a normal material choice. For Glisse React controls see [component usage](knowledge/guides/glisse-component-reference.md). For true optics use `knowledge/guides/liquid-glass-optics.md`; validate actual background refraction, readable foreground and browser fallback. Do not recreate rejected decorative imitation.
- **VERIFIED** means actual applicable product evidence, not a repository CI pass. **STATIC CHECK**, **DEMO ONLY**, **NOT TESTED**, **BLOCKED** distinguish limitations. CAPTURED_FOR_REVIEW is not verification. No unresolved confirmed defect may be called VERIFIED. Report the limitation and required next check. A scanner is not a designer.

## 4. Efficient on-demand reference routing

Use `engine/mauforma.py` for search, planning and execution. Read one primary guide plus at most two supporting guides per batch. Follow `next` for required sections and selected sources. Use `excerpt GUIDE SECTION --token-budget N` for paged reading and `remaining` when a full guide has partially read sections. Mark reading after the last page. Mandatory checks apply independently of the loading budget. Follow typed prerequisites and selected capability links. Related references are optional.

If Python is unavailable, apply the same workflow manually using `core/WORKFLOW.md`, `knowledge/guides/reference-routing.md` and the domain maps in maps/README.md. The generated legacy catalog is a compatibility view, not a separate execution policy. For detailed interpretation use `knowledge/guides/execution-handbook.en.md`. Source acknowledgements are in ACKNOWLEDGMENTS.md; Chinese: README.zh-CN.md.

### Opt-in tools

Use the graph to find task-specific methods, source and diagnostics. Run actual project tests and `knowledge/guides/browser-qa-protocol.md` checks. No global installations, crawling or hooks. A study is not an approved dependency or proof of production quality.
