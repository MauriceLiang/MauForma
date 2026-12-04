<div align="center">

# MauForma

**Design with intent. Build with precision.**

**Framework-agnostic Web UI/UX Design & Frontend Engineering Skill**
面向高品质界面、精致动效与可验证工程交付的 AI Agent Skill。

[English](README.md) · [简体中文](README.zh-CN.md)

[Overview](#overview) · [Capabilities](#capabilities) · [Quick start](#quick-start) · [Reference guide](#reference-guide) · [Quality assurance](#quality-assurance) · [Acknowledgments](#open-source-influences-and-acknowledgments)

</div>

---

## Overview

MauForma is an Agent Skill for designing, implementing and reviewing real Web products. It helps AI agents understand user tasks and actual content before choosing layout, typography, components, design tokens, accessible interactions and motion.

It is **not** a UI library, one-size-fits-all dashboard template, animation-engine installer or automated promise of visual quality. The active design authority is the user and their project, not the Skill.

The **single Agent entrypoint is [SKILL.md](SKILL.md)** (English-first and task-routed). A [concise English execution handbook](references/execution-handbook.en.md) and task-specific [references](references/) and [scripts](scripts/) provide the details. For documentation in Chinese, use the complete [简体中文 README](README.zh-CN.md); it is not a second runtime instruction file.

## Contextual reference routing

The [reference router](references/reference-routing.md) recommends stage-specific guides from confirmed task facets, active framework and actual findings. Bilingual query matches remain unconfirmed hints; the router respects specialist authorization, tracks unread work, and leaves mandatory gates independent of the reading budget. Use `python3 scripts/route_references.py --list` to discover routes, or `python3 scripts/route_references.py --lookup "scroll performance"` for specific guides. The static SKILL.md table remains available as a fallback. Repository tests validate coverage and routing contracts, not Agent compliance.

## Content-driven composition

MauForma separates engineering component boundaries from visible surfaces. It maps real content, focal hierarchy and alignment before painting containers, compares recomposed open/weak-shell alternatives for shell-dominated pages, and reviews major surfaces across different layout wrappers. Coverage and nesting metrics trigger review, never a universal card quota. Real values, scope, accessibility and actions must remain intact. See [layout archetype selection](references/layout-archetype-selection.md) and [page design review](references/page-design-review-gate.md).

## Advanced design craft

[Advanced design craft](references/advanced-design-craft.md) distills the nine source studies into independent composition, typography, art direction, media and interaction decisions. Use the [seven runnable design studies](examples/design-studies/README.md) for content-first dashboards, analysis, settings, graph workspaces, editorial reading, reversible process displays and shared-subject route transitions. Select by confirmed content and task with `python3 scripts/search_design_studies.py --list` or the router's `--craft-facet` option; technique studies remain explicitly distinguished from product references. No external Skill or commercial template is required. Automated tests do not establish independent design quality.

## Spatial and motion continuity

[Spatial motion continuity](references/spatial-motion-continuity.md) maps real route/object relationships before choosing persistent shell, shared identity, layout handoff or theme changes. The original route study demonstrates measured interruptible geometry and actual history; use the graph validator and motion rehearsal, not a generic route fade. No extra dependency or automatic expressive-motion authorization.

## Capabilities

| Area | What MauForma does |
| --- | --- |
| User experience | Audience, user journeys, information architecture, content hierarchy |
| Visual direction | Typography, palettes, spacing, art direction and composition |
| Component engineering | Existing component systems, reusable primitives, interaction states |
| Motion design | 123 searchable Web motion recipes, 22 curated effect terms, original signature-effect composition, continuity and real-world reduced-motion behavior |
| Quality assurance | Real-page visual review, accessibility, keyboard behavior, responsive boundaries |
| Evidence workflows | Design DNA, token drift, scoped code review, motion frame evidence and resumable feature tasks |

**Supported interfaces:** Vue/Nuxt, React/Next, Svelte/SvelteKit, Angular, Solid, Astro, standard Web technologies and Web frontends embedded in Electron/Tauri. Native SwiftUI, AppKit and Android views are not direct code targets.

**Product modes:** Operate, Read, Persuade and Experience. A product can use different modes on different pages; none is a mandatory house style. MauForma does not impose mobile layouts on desktop-only tools or require dramatic animation on dense workbenches.

## Design and engineering principles

1. **Respect the existing product.** Preserve approved branding, layout choices, data behavior, navigation and technical stack unless the user requests a change.
2. **Solve information architecture before decoration.** Prioritize actual content, authentic controls and the real primary task.
3. **Component library first where interaction exists.** Select a product-appropriate component strategy after inspecting real existing imports, native controls and visual identity. Converge inconsistent same-role controls with shared tokens and test their **expanded menus**—native OS select popups may not be fully stylable. Avoid forcing a new library into a coherent lightweight/native UI. See [Control Consistency](references/component-consistency-and-selection-gate.md).
4. **Headings must stand alone by default (Gate H-S).** Start with **one clear heading, no explanatory pretitle**. Identify existing and new title prefixes by structural role, **not color, font, size or language**, across H1–H6, cards and dialogs. If removal loses no independent information, DELETE; a generic “adds context” claim is not a reason to KEEP. Preserve genuine breadcrumbs, chapters, brand narratives, sources and status information, preferably in their rightful UI position. A remaining above-heading label requires evidence of both information value and placement necessity. For real-page polishing, use the [title-prefix audit](scripts/audit_title_prefixes.mjs) and [review-closure validator](scripts/validate_title_prefix_review.mjs), and verify the rendered result (Gate H-S for all heading levels; the pre-existing strict operational H1 **Gate H0** also remains in force; see [role gate](references/title-prefix-role-gate.md), [page-header policy](references/page-header-antipatterns.md)).
5. **Do not attach decorative colored edge bars to cards.** For new and existing Card/Panel/Section surfaces, reject colored strips that merge into a rounded edge. A semantic external marker must be separate and visibly spaced; focus, progress and charts retain their real function ([Gate S0](references/surface-edge-accent-gate.md)).
6. **Motion is behavioral craft.** Show immediate response, preserve state continuity, respect reduced motion and allow interruption. Strong effects are valuable when purposeful, not by default ([Motion Craft](references/motion-craft-and-continuity.md); [Motion Rehearsal](references/motion-rehearsal-and-evidence.md)).
7. **Verify, don't merely assert.** Static checks are hints. A synthetic demo is not evidence that the user's real product, API or actual animation passed.

**Layout and reading feasibility (Gate LO):** A page can compile and its grid can align while two independent pills overlap or one Badge background obscures neighboring metadata. For new pages and existing UI polish, audit compact label surfaces and readable text at real supported viewports and 200% text zoom; repair the layout and verify with screenshots. Use [`scripts/audit_label_collisions.mjs`](scripts/audit_label_collisions.mjs) or the integrated layout/defect tools and the [universal legibility gate](references/visual-overlap-and-legibility-gate.md). Geometry warnings are review evidence, not a substitute for visual judgment.

## Quick start

Install this repository as a Skill in your Agent's supported skills directory and invoke **mauforma** for Web product tasks. The actual installation path depends on the Agent host. Most design guidance is reference documentation; **do not install every listed library**.

Example commands (run from the MauForma repository root; target paths are examples):

- Search by real product intent: python3 scripts/search_design_knowledge.py --query "content reading" --mode Read
- Explore suitable visual tools: python3 scripts/search_visual_tech.py --goal "interactive data visualization"
- Audit target frontend source: python3 scripts/audit_frontend.py ./src --format json
- Audit changed files with precise findings: python3 scripts/mauforma_check.py --root ./target-app --changed src/Page.vue --format json
- Inspect design token drift: python3 scripts/check_design_drift.py --root ./target-app --format json
- Capture optional frame evidence (requires a running dev app plus installed Playwright/Chromium): node scripts/motion_rehearsal.mjs --url http://localhost:3000 --scenario ./my-motion-scenario.json
- Run repository checks: python3 scripts/validate_web_skill.py ; python3 scripts/validate_skill_hygiene.py ; python3 -m unittest discover -s tests -v

### Interactive examples

[Motion Continuity Lab](assets/motion-continuity-lab.html) is an **original synthetic demonstration**, showing selected state, spatial transition and input feedback. To inspect motion with Playwright, run a local static HTTP server and the bundled example [scenario](assets/motion-continuity-lab.scenario.json); this proves only the lab behavior and does not verify a real product.

[Contextual visual language](references/contextual-visual-language.md) supports role-based shape, typography, gradients and ordinary translucent/frosted materials as normal design choices. Experimental optical Liquid Glass is optional and needs specific authorization; see [optics guidance](references/liquid-glass-optics.md) and [the isolated optical lab](assets/liquid-glass-layer-lab.html). Respect contrast, browser compatibility, performance and fallbacks. [Interaction archetypes](references/interaction-archetype-selection.md) guide actual workflow, risk/recovery and responsive interaction decisions.

## Efficient execution and boundaries

The execution entrypoint routes tasks into a small number of relevant reference documents, generally **one primary guide plus necessary support, not the whole library**. Token counts and model-task efficiency require real measurements; static docs cannot prove faster execution. Use the shortest effective workflow:

| Mode | Typical work | Verification |
| --- | --- | --- |
| shape | New project or major design | Real layout and flows, target viewport |
| polish | Existing interface refinement | Before/after actual page and relevant states |
| review | Independent critique | Findings with evidence, no unrequested code edits |
| fidelity | Authorized Figma implementation | Source design and same-viewport comparison |
| fix | Localized defect | Reproduction, minimal change and targeted regression |

### Evidence boundaries

**VERIFIED** requires direct evidence on the affected real product pages and flows. **STATIC CHECK** is source inspection only. **DEMO ONLY** covers bundled synthetic pages. **NOT TESTED** and **BLOCKED** must be reported honestly. A generated screenshot, heuristic scanner or simulated backend is not a substitute for functional/browser QA.

The agent must not silently install global hooks, change user branding, replace the framework, clone protected design assets, capture private websites or upload customer screenshots. Read [English execution handbook](references/execution-handbook.en.md) and [evidence workflow guide](references/skill-gap-workflows.md) for precise boundaries.

## Reference guide

| Task | Reference |
| --- | --- |
| Design craft and critique | [Design Craft Loop](references/design-craft-loop.md), [visual critique](references/visual-critique-loop.md) |
| Product discovery and direction | [Design discovery](references/design-discovery-interview.md), [page modes](references/product-experience-routing-gate.md) |
| Visual hierarchy and composition | [Composition-first](references/composition-first-design.md), [visual QA](references/visual-qa.md) |
| Components and system design | [Component Library First](references/component-library-first-gate.md), [control consistency & selection](references/component-consistency-and-selection-gate.md), [shared design system](references/design-system.md) |
| Forms and navigation | [Settings/form layout](references/settings-form-layout-gate.md), [navigation architecture](references/navigation-architecture.md) |
| Motion and continuity | [Curated motion vocabulary & creative combinations](references/expressive-motion-vocabulary.md), [Motion Craft](references/motion-craft-and-continuity.md), [Rehearsal](references/motion-rehearsal-and-evidence.md) |
| Browser and accessibility | [Browser QA](references/browser-qa-protocol.md), [Visual QA](references/visual-qa.md) |
| Figma fidelity | [Figma workflow](references/figma-fidelity-workflow.md) |
| Scripted evidence | [Executable workflows](references/skill-gap-workflows.md), [English handbook](references/execution-handbook.en.md) |

The Phase-2 reference migration is complete with a **bounded second-pass semantic review**: **83** formerly Chinese reference guides were translated into English, while **4** guides were already English. The Chinese [`semantic-boundaries.zh-CN.md`](references/semantic-boundaries.zh-CN.md) is intentionally retained for bilingual rule comparison and semantic regression. The [translation contract](assets/i18n-phase2-translation-contract.json) preserves original Chinese-to-English test pairs, and the [review record](assets/i18n-phase2-semantic-review.md) documents the evidence and its limits. Neither static checks nor this review prove perfect translation equivalence or real-world Agent performance; consult the bilingual rules when intent or exceptions are ambiguous. For source-by-source traceability and the B01–B15 Chinese/English clause matrix, maintainers can use the [Chinese-origin semantic regression matrix](assets/i18n-semantic-regression-matrix.zh-CN.md); it is not part of default Agent context.

## Execution boundaries

For a task-specific ambiguity, consult **only the relevant rule** in [English execution boundaries](references/semantic-boundaries.en.md); the [Chinese counterpart](references/semantic-boundaries.zh-CN.md) documents the same triggers and exceptions. The [structured rules](assets/semantic-boundary-contract.json) support maintenance tests, **not default Agent context**. The README's upstream acknowledgments below provide links and credits; historical source-by-source audits are not bundled as runtime instructions.

User permissions, browser evidence, Figma access and supported locales are determined from the current project. Document checks do not prove that any Agent model will execute a real UI task correctly.

## Quality assurance

Checks cover Skill structure, routing, token and UI design contracts, component strategy, visual anti-patterns and browser smoke tests on **synthetic fixtures**. They cannot validate an arbitrary external application without its source, runtime and explicit permissions.

- Repository quality: [GitHub Actions](.github/workflows/skill-quality.yml).
- Test source: [tests](tests/) and [scripts](scripts/).
- Design QA: actual states, focus/keyboard behavior, supported locales, typography, scroll reachability, responsive bounds and motion preferences.
- Locale QA: bilingual README presence and consistent English runtime boundaries, without assuming an English product UI.

## Scroll-led creative production

For authorized story-led sites, [scroll-scene design](references/scroll-scene-design.md) covers reference selection, original media direction, eight reusable implementations, reversible progress beats, performance and desktop/mobile checkpoint evidence. Run `node scripts/scrollshot.mjs http://localhost:5173 ./scroll-evidence --reduced` from the target project with Playwright available. Screenshots and diagnostics require visual review; they do not replace product interaction tests. Ordinary workspaces and dashboards retain task-first design.

### Original creative references and handoff

The [nine original runnable studies](examples/creative-scenes/README.md), [scene matching](references/creative-scene-selection.md), [measured heuristics](references/measured-design-heuristics.md), [source-complete handoff](references/full-source-handoff.md) and [scroll performance evidence](references/scroll-performance-evidence.md) extend creative implementation. These are procedural examples, not upstream commercial templates or evidence of equal production aesthetics. Generate the original sample video locally before testing video scenes.

## Open source influences and acknowledgments

MauForma is informed by generous public design and frontend engineering work. Special thanks to **Benji Taylor's Stageshow** for its thoughtful treatment of motion narratives, causality, continuity, choreography, frame evidence and independent review. The general principles are adapted into original framework-agnostic guidance for real applications, not copied as a React animation kit or demo code.

### Design Skills and methodology

- [Scrolltide AI Studio](https://github.com/scrolltide/ai-studio-skill) — MIT-licensed scroll patterns and checkpoint capture, adapted for contextual design; [MIT notice](assets/scroll-patterns-mit-license.txt). Commercial builds and media are excluded.


| Project | Lessons and inspiration |
| --- | --- |
| [Stageshow — Benji Taylor](https://github.com/benjitaylor/skills/tree/main/stageshow) | Motion narrative and frame-based rehearsal |
| [Frontend Design — Anthropic](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | Authorial direction and non-template UI |
| [Impeccable — Paul Bakaus](https://github.com/pbakaus/impeccable) | Systematic visual craft |
| [Taste Skill — senlindesign](https://github.com/senlindesign/taste-skill) | Design DNA, evidence and judgment |
| [Taste Skill — Leonxlnx](https://github.com/Leonxlnx/taste-skill) | Visual variation and verification |
| [Theme Factory — Anthropic](https://github.com/anthropics/skills/tree/main/skills/theme-factory) | Consistent theme selection |
| [Designer Skills — julianoczkowski](https://github.com/julianoczkowski/designer-skills) | Brief-to-task and iterative review |
| [UI/UX Pro Max — nextlevelbuilder](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Searchable direction knowledge and page overrides |
| [Web Design Guidelines — Vercel](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines) | File/line-specific UI critique |
| [Composition Patterns — Vercel](https://github.com/vercel-labs/agent-skills/tree/main/skills/composition-patterns) | Better component state boundaries |
| [React Best Practices — Vercel](https://github.com/vercel-labs/agent-skills/tree/main/skills/react-best-practices) | React rendering, requests and bundles |
| [Vue Best Practices — vuejs-ai](https://github.com/vuejs-ai/skills/tree/main/skills/vue-best-practices) | Vue component and reactivity contracts |
| [Webapp Testing — Anthropic](https://github.com/anthropics/skills/tree/main/skills/webapp-testing) | Real browser evidence |
| [Figma Implement Design — OpenAI](https://github.com/openai/skills/tree/main/skills/.curated/figma-implement-design) | Faithful design-to-code workflows |

Additional Stageshow references: [Motion](https://github.com/benjitaylor/skills/blob/main/stageshow/references/motion.md), [Choreography](https://github.com/benjitaylor/skills/blob/main/stageshow/references/choreography.md), [Verify](https://github.com/benjitaylor/skills/blob/main/stageshow/references/verify.md), [Rehearse](https://github.com/benjitaylor/skills/blob/main/stageshow/references/rehearse.md), and [Review](https://github.com/benjitaylor/skills/blob/main/stageshow/references/review.md).

### Specifications and design ecosystems

Thanks to [IBM Carbon](https://carbondesignsystem.com/), [Material Design](https://m3.material.io/), [W3C WAI/WCAG](https://www.w3.org/WAI/standards-guidelines/wcag/), [MDN](https://developer.mozilla.org/), [WebKit](https://webkit.org/), [Lucide](https://lucide.dev/), [Tabler Icons](https://tabler.io/icons) and [Phosphor Icons](https://phosphoricons.com/).

Technology ecosystem references include [Motion](https://motion.dev/), [GSAP](https://gsap.com/), [Anime.js](https://animejs.com/), [AutoAnimate](https://auto-animate.formkit.com/), [Rive](https://rive.app/), [LottieFiles](https://lottiefiles.com/), [React Bits](https://reactbits.dev/), [Vue Bits](https://vue-bits.dev/), [Reka UI](https://reka-ui.com/), [Radix](https://www.radix-ui.com/primitives), [shadcn/ui](https://ui.shadcn.com/), [shadcn-vue](https://www.shadcn-vue.com/), [Ant Design](https://ant.design/), [Element Plus](https://element-plus.org/), [Three.js](https://threejs.org/), [PixiJS](https://pixijs.com/) and [ECharts](https://echarts.apache.org/). They are potential references, **not automatic dependencies**.

MauForma does not claim any upstream author's endorsement. This README acknowledgment does not replace third-party licenses when actual code, icons, fonts or assets are reused. The retained [Lucide license notice](assets/icon-art-direction-lucide-license.txt) governs the bundled Lucide sample artwork. Consult the original project's license and API documentation before redistributing anything.

[简体中文文档](README.zh-CN.md) · [GitHub Releases](https://github.com/MauriceLiang/MauForma/releases)
