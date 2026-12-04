# quality knowledge map

Generated from canonical graph metadata; do not edit this index.

## resource-assets-proactive-audit-trigger-cases

resource.assets.proactive-audit-trigger-cases · proactive-audit-trigger-cases.json · catalog · engineering-reference

Source: [resource.assets.proactive-audit-trigger-cases](../resources/data/proactive-audit-trigger-cases.json)


## resource-assets-surface-edge-accent-cases

resource.assets.surface-edge-accent-cases · surface-edge-accent-cases.json · catalog · engineering-reference

Source: [resource.assets.surface-edge-accent-cases](../resources/data/surface-edge-accent-cases.json)


## resource-examples-real-project-benchmark-template

resource.examples.real-project-benchmark.template · real-project-benchmark.template.json · catalog · engineering-reference

Source: [resource.examples.real-project-benchmark.template](../laboratory/examples/real-project-benchmark.template.json)


## guide-browser-qa-protocol

guide.browser-qa-protocol · browser qa protocol · guide · legacy-unreviewed

Source: [guide.browser-qa-protocol](../knowledge/guides/browser-qa-protocol.md)


## guide-good-vs-bad

guide.good-vs-bad · good vs bad · guide · legacy-unreviewed

Source: [guide.good-vs-bad](../knowledge/guides/good-vs-bad.md)


## guide-page-design-review-gate

guide.page-design-review-gate · page design review gate · guide · legacy-unreviewed

Source: [guide.page-design-review-gate](../knowledge/guides/page-design-review-gate.md)


## guide-proactive-visual-defect-discovery-gate

guide.proactive-visual-defect-discovery-gate · proactive visual defect discovery gate · guide · legacy-unreviewed

Source: [guide.proactive-visual-defect-discovery-gate](../knowledge/guides/proactive-visual-defect-discovery-gate.md)


## guide-quality-antipatterns-by-page-type

guide.quality-antipatterns-by-page-type · quality antipatterns by page type · guide · legacy-unreviewed

Source: [guide.quality-antipatterns-by-page-type](../knowledge/guides/quality-antipatterns-by-page-type.md)


## guide-real-project-benchmark

guide.real-project-benchmark · real project benchmark · guide · legacy-unreviewed

Source: [guide.real-project-benchmark](../knowledge/guides/real-project-benchmark.md)


## guide-surface-edge-accent-gate

guide.surface-edge-accent-gate · surface edge accent gate · guide · legacy-unreviewed

Source: [guide.surface-edge-accent-gate](../knowledge/guides/surface-edge-accent-gate.md)


## guide-ui-review-rubric

guide.ui-review-rubric · ui review rubric · guide · legacy-unreviewed

Source: [guide.ui-review-rubric](../knowledge/guides/ui-review-rubric.md)


## guide-visual-overlap-and-legibility-gate

guide.visual-overlap-and-legibility-gate · visual overlap and legibility gate · guide · legacy-unreviewed

Source: [guide.visual-overlap-and-legibility-gate](../knowledge/guides/visual-overlap-and-legibility-gate.md)


## guide-visual-qa

guide.visual-qa · visual qa · guide · legacy-unreviewed

Source: [guide.visual-qa](../knowledge/guides/visual-qa.md)


## rule-content-first

rule.content-first · Design content hierarchy and compare actual compositions; no blanket ban on cards. · principle · active-contract

- requires: [guide.recursive-composition](../knowledge/guides/recursive-composition.md)
- verified_by: [resource.scripts.audit-page-design](../verification/tools/audit_page_design.mjs), [resource.scripts.validate-page-design-review](../verification/tools/validate_page_design_review.mjs)

## resource-scripts-validate-glisse-vendor

resource.scripts.validate-glisse-vendor · validate_glisse_vendor.py · repository-check · engineering-reference

Source: [resource.scripts.validate-glisse-vendor](../verification/tools/validate_glisse_vendor.py)


## resource-tests-glisse-showcase-browser-smoke

resource.tests.glisse-showcase-browser-smoke · glisse_showcase_browser_smoke.mjs · repository-check · engineering-reference

Source: [resource.tests.glisse-showcase-browser-smoke](../tests/glisse_showcase_browser_smoke.mjs)


## rule-charts

rule.charts · Verify plot geometry, axes, legend and comparable scales; do not equalize unrelated charts merely by container height. · rule · active-contract

- requires: [guide.chart-interior-alignment](../knowledge/guides/chart-interior-alignment.md)
- verified_by: [verification.charts](../knowledge/guides/chart-interior-alignment.md)

## rule-component-motion

rule.component-motion · Inventory operated components; verify meaningful local feedback and interruption, not just route fades. · rule · active-contract

- requires: [guide.component-motion-choreography-gate](../knowledge/guides/component-motion-choreography-gate.md)
- verified_by: [verification.component-motion](../knowledge/guides/component-motion-choreography-gate.md)
- specializes: [rule.motion](quality.md#rule-motion)

## rule-components

rule.components · Reuse compatible accessible component stack; confirm actual states and ownership. · rule · active-contract

- requires: [guide.component-library-first-gate](../knowledge/guides/component-library-first-gate.md)
- verified_by: [verification.components](../knowledge/guides/component-consistency-and-selection-gate.md)

## rule-copy

rule.copy · Check meaningful heading roles and redundant prefixes in affected UI. · rule · active-contract

- requires: [guide.title-prefix-role-gate](../knowledge/guides/title-prefix-role-gate.md)
- verified_by: [resource.scripts.audit-title-prefixes](../verification/tools/audit_title_prefixes.mjs), [resource.scripts.validate-title-prefix-review](../verification/tools/validate_title_prefix_review.mjs)

## rule-creative

rule.creative · Choose scene by actual interaction/media requirements; verify WebGL fallback and do not copy proprietary assets. · rule · active-contract

- requires: [guide.creative-scene-selection](../knowledge/guides/creative-scene-selection.md)
- verified_by: [verification.creative](../knowledge/guides/creative-scene-selection.md)

## rule-edge

rule.edge · No decorative attached surface rail; preserve genuine focus and data marks. · rule · active-contract

- requires: [guide.surface-edge-accent-gate](../knowledge/guides/surface-edge-accent-gate.md)
- verified_by: [resource.scripts.audit-surface-edges](../verification/tools/audit_surface_edges.mjs)

## rule-expressive

rule.expressive · Choose subject-specific expressive motion with meaningful payoff, budget and reduced-motion alternative. · rule · active-contract

- requires: [guide.expressive-motion-vocabulary](../knowledge/guides/expressive-motion-vocabulary.md)
- verified_by: [verification.expressive](../knowledge/guides/motion-craft-and-continuity.md)
- specializes: [rule.motion](quality.md#rule-motion)

## rule-fidelity

rule.fidelity · Use accessible actual source and approved design; compare matched conditions and disclose inaccessible states. · rule · active-contract

- requires: [guide.figma-fidelity-workflow](../knowledge/guides/figma-fidelity-workflow.md)
- verified_by: [verification.fidelity](../knowledge/guides/figma-fidelity-workflow.md)

## rule-forms

rule.forms · Inspect actual expanded controls, label geometry, values and keyboard behavior. · rule · active-contract

- requires: [guide.settings-form-layout-gate](../knowledge/guides/settings-form-layout-gate.md)
- verified_by: [resource.scripts.audit-form-controls](../verification/tools/audit_form_controls.mjs), [resource.scripts.validate-form-control-review](../verification/tools/validate_form_control_review.mjs)

## rule-framework

rule.framework · Preserve active stack, verify actual compatible APIs, SSR and dependency boundaries. · rule · active-contract

- requires: [guide.framework-support-matrix](../knowledge/guides/framework-support-matrix.md)

## rule-icons

rule.icons · Choose real icons by semantic role and coherent family; verify rendered optical weight and accessible label. · rule · active-contract

- requires: [guide.icon-art-direction-gate](../knowledge/guides/icon-art-direction-gate.md)
- verified_by: [verification.icons](../knowledge/guides/icon-art-direction-gate.md)

## rule-monitor

rule.monitor · Model actual async run state, action ownership, retries and logs; avoid fake work outcomes. · rule · active-contract

- requires: [guide.task-center-run-monitor-design](../knowledge/guides/task-center-run-monitor-design.md)
- verified_by: [verification.monitor](../knowledge/guides/task-center-run-monitor-design.md)

## rule-motion

rule.motion · Preserve state identity, interruptibility, reduced motion and real evidence. · rule · active-contract

- requires: [guide.motion-craft-and-continuity](../knowledge/guides/motion-craft-and-continuity.md)
- verified_by: [resource.scripts.motion-rehearsal](../verification/tools/motion_rehearsal.mjs)

## rule-navigation

rule.navigation · Separate destinations, local views, actions and context selectors; preserve navigation and state across supported widths. · rule · active-contract

- requires: [guide.navigation-architecture](../knowledge/guides/navigation-architecture.md)
- verified_by: [verification.navigation](../knowledge/guides/navigation-architecture.md)

## rule-optics

rule.optics · Verify actual optical background sampling, material readability and fallback; no fake fidelity. · rule · active-contract

- requires: [guide.liquid-glass-optics](../knowledge/guides/liquid-glass-optics.md)
- verified_by: [verification.optical-product](../knowledge/guides/liquid-glass-optics.md)

## rule-overlap

rule.overlap · No independent text/control clipping or collisions; preserve reachable scroll end. · rule · active-contract

- requires: [guide.visual-overlap-and-legibility-gate](../knowledge/guides/visual-overlap-and-legibility-gate.md)
- verified_by: [resource.scripts.audit-label-collisions](../verification/tools/audit_label_collisions.mjs), [resource.scripts.audit-rendered-layout](../verification/tools/audit_rendered_layout.mjs)

## rule-product-review

rule.product-review · Review the rendered whole page, actual interaction and visual quality; repair and recapture. · rule · active-contract

- requires: [guide.page-design-review-gate](../knowledge/guides/page-design-review-gate.md)
- verified_by: [resource.scripts.audit-page-design](../verification/tools/audit_page_design.mjs), [resource.scripts.validate-page-design-review](../verification/tools/validate_page_design_review.mjs)

## rule-reference

rule.reference · Verify provenance and authorized scope; distinguish observed from inferred; transfer principles rather than identifiable assets. · rule · active-contract

- requires: [guide.design-reference-learning-gate](../knowledge/guides/design-reference-learning-gate.md)
- verified_by: [verification.reference](../knowledge/guides/design-reference-learning-gate.md)

## rule-scroll

rule.scroll · Preserve native scrolling, reversible progress, media budget and accessible reduced-motion fallback. · rule · active-contract

- requires: [guide.scroll-scene-design](../knowledge/guides/scroll-scene-design.md)
- verified_by: [verification.scroll](../knowledge/guides/scroll-performance-evidence.md)
- specializes: [rule.motion](quality.md#rule-motion)

## rule-spacing

rule.spacing · Map semantic spacing roles; fix inherited defects while preserving good peer gaps. · rule · active-contract

- requires: [guide.semantic-spacing-rhythm-gate](../knowledge/guides/semantic-spacing-rhythm-gate.md)
- verified_by: [verification.spacing](../knowledge/guides/semantic-spacing-rhythm-gate.md)

## rule-workspace

rule.workspace · Map actual work object, integrated capability, action and recovery paths; keep notice timing and scope consistent. · rule · active-contract

- requires: [guide.product-experience-integration](../knowledge/guides/product-experience-integration.md)
- verified_by: [verification.workspace](../knowledge/guides/product-experience-integration.md)

## resource-scripts-audit-existing-visual-defects

resource.scripts.audit-existing-visual-defects · audit_existing_visual_defects.mjs · tool · engineering-reference

Source: [resource.scripts.audit-existing-visual-defects](../verification/tools/audit_existing_visual_defects.mjs)


## resource-scripts-audit-frontend

resource.scripts.audit-frontend · audit_frontend.py · tool · engineering-reference

Source: [resource.scripts.audit-frontend](../verification/tools/audit_frontend.py)


## resource-scripts-browser-qa

resource.scripts.browser-qa · browser_qa.mjs · tool · engineering-reference

Source: [resource.scripts.browser-qa](../verification/tools/browser_qa.mjs)


## resource-scripts-mauforma-check

resource.scripts.mauforma-check · mauforma_check.py · tool · engineering-reference

Source: [resource.scripts.mauforma-check](../verification/tools/mauforma_check.py)


## resource-scripts-validate-proactive-audit

resource.scripts.validate-proactive-audit · validate_proactive_audit.py · tool · engineering-reference

Source: [resource.scripts.validate-proactive-audit](../verification/tools/validate_proactive_audit.py)


## resource-scripts-validate-real-project-benchmark

resource.scripts.validate-real-project-benchmark · validate_real_project_benchmark.mjs · tool · engineering-reference

Source: [resource.scripts.validate-real-project-benchmark](../verification/tools/validate_real_project_benchmark.mjs)


## resource-scripts-validate-surface-edge-accent

resource.scripts.validate-surface-edge-accent · validate_surface_edge_accent.py · tool · engineering-reference

Source: [resource.scripts.validate-surface-edge-accent](../verification/tools/validate_surface_edge_accent.py)


## topic-audit

topic.audit · audit · topic · legacy-unreviewed

- primary: [guide.proactive-visual-defect-discovery-gate](../knowledge/guides/proactive-visual-defect-discovery-gate.md)
- related_to: [guide.visual-critique-loop](../knowledge/guides/visual-critique-loop.md), [guide.page-design-review-gate](../knowledge/guides/page-design-review-gate.md), [guide.visual-qa](../knowledge/guides/visual-qa.md), [guide.browser-qa-protocol](../knowledge/guides/browser-qa-protocol.md), [guide.ui-review-rubric](../knowledge/guides/ui-review-rubric.md), [guide.quality-antipatterns-by-page-type](../knowledge/guides/quality-antipatterns-by-page-type.md), [guide.good-vs-bad](../knowledge/guides/good-vs-bad.md), [resource.scripts.audit-existing-visual-defects](../verification/tools/audit_existing_visual_defects.mjs), [resource.scripts.audit-frontend](../verification/tools/audit_frontend.py), [resource.scripts.mauforma-check](../verification/tools/mauforma_check.py), [resource.scripts.browser-qa](../verification/tools/browser_qa.mjs), [resource.scripts.validate-proactive-audit](../verification/tools/validate_proactive_audit.py), [resource.assets.proactive-audit-trigger-cases](../resources/data/proactive-audit-trigger-cases.json)
- verified_by: [guide.page-design-review-gate](../knowledge/guides/page-design-review-gate.md), [resource.scripts.audit-page-design](../verification/tools/audit_page_design.mjs), [resource.scripts.validate-page-design-review](../verification/tools/validate_page_design_review.mjs)

## topic-benchmark

topic.benchmark · benchmark · topic · legacy-unreviewed

- primary: [guide.real-project-benchmark](../knowledge/guides/real-project-benchmark.md)
- related_to: [resource.scripts.validate-real-project-benchmark](../verification/tools/validate_real_project_benchmark.mjs), [resource.examples.real-project-benchmark.template](../laboratory/examples/real-project-benchmark.template.json)

## topic-edge

topic.edge · edge · topic · legacy-unreviewed

- primary: [guide.surface-edge-accent-gate](../knowledge/guides/surface-edge-accent-gate.md)
- related_to: [guide.sidebar-selection-indicator-gate](../knowledge/guides/sidebar-selection-indicator-gate.md), [resource.scripts.validate-surface-edge-accent](../verification/tools/validate_surface_edge_accent.py), [resource.assets.surface-edge-accent-cases](../resources/data/surface-edge-accent-cases.json)
- verified_by: [guide.surface-edge-accent-gate](../knowledge/guides/surface-edge-accent-gate.md), [resource.scripts.audit-surface-edges](../verification/tools/audit_surface_edges.mjs)

## topic-overlap

topic.overlap · overlap · topic · legacy-unreviewed

- primary: [guide.visual-overlap-and-legibility-gate](../knowledge/guides/visual-overlap-and-legibility-gate.md)
- related_to: [guide.grid-alignment-and-viewport-safety](../knowledge/guides/grid-alignment-and-viewport-safety.md), [guide.typography-hierarchy](../knowledge/guides/typography-hierarchy.md), [resource.scripts.validate-layout-integrity](../verification/tools/validate_layout_integrity.py)
- verified_by: [guide.visual-overlap-and-legibility-gate](../knowledge/guides/visual-overlap-and-legibility-gate.md), [resource.scripts.audit-label-collisions](../verification/tools/audit_label_collisions.mjs), [resource.scripts.audit-rendered-layout](../verification/tools/audit_rendered_layout.mjs)

## resource-scripts-audit-form-controls

resource.scripts.audit-form-controls · audit_form_controls.mjs · verification · engineering-reference

Source: [resource.scripts.audit-form-controls](../verification/tools/audit_form_controls.mjs)


## resource-scripts-audit-label-collisions

resource.scripts.audit-label-collisions · audit_label_collisions.mjs · verification · engineering-reference

Source: [resource.scripts.audit-label-collisions](../verification/tools/audit_label_collisions.mjs)


## resource-scripts-audit-page-design

resource.scripts.audit-page-design · audit_page_design.mjs · verification · engineering-reference

Source: [resource.scripts.audit-page-design](../verification/tools/audit_page_design.mjs)


## resource-scripts-audit-regional-composition

resource.scripts.audit-regional-composition · audit_regional_composition.mjs · verification · engineering-reference

Source: [resource.scripts.audit-regional-composition](../verification/tools/audit_regional_composition.mjs)


## resource-scripts-audit-rendered-layout

resource.scripts.audit-rendered-layout · audit_rendered_layout.mjs · verification · engineering-reference

Source: [resource.scripts.audit-rendered-layout](../verification/tools/audit_rendered_layout.mjs)


## resource-scripts-audit-surface-edges

resource.scripts.audit-surface-edges · audit_surface_edges.mjs · verification · engineering-reference

Source: [resource.scripts.audit-surface-edges](../verification/tools/audit_surface_edges.mjs)


## resource-scripts-audit-title-prefixes

resource.scripts.audit-title-prefixes · audit_title_prefixes.mjs · verification · engineering-reference

Source: [resource.scripts.audit-title-prefixes](../verification/tools/audit_title_prefixes.mjs)


## resource-scripts-motion-rehearsal

resource.scripts.motion-rehearsal · motion_rehearsal.mjs · verification · engineering-reference

Source: [resource.scripts.motion-rehearsal](../verification/tools/motion_rehearsal.mjs)


## resource-scripts-validate-continuity-graph

resource.scripts.validate-continuity-graph · validate_continuity_graph.py · verification · engineering-reference

Source: [resource.scripts.validate-continuity-graph](../verification/tools/validate_continuity_graph.py)


## resource-scripts-validate-form-control-review

resource.scripts.validate-form-control-review · validate_form_control_review.mjs · verification · engineering-reference

Source: [resource.scripts.validate-form-control-review](../verification/tools/validate_form_control_review.mjs)


## resource-scripts-validate-page-design-review

resource.scripts.validate-page-design-review · validate_page_design_review.mjs · verification · engineering-reference

Source: [resource.scripts.validate-page-design-review](../verification/tools/validate_page_design_review.mjs)


## resource-scripts-validate-title-prefix-review

resource.scripts.validate-title-prefix-review · validate_title_prefix_review.mjs · verification · engineering-reference

Source: [resource.scripts.validate-title-prefix-review](../verification/tools/validate_title_prefix_review.mjs)


## verification-charts

verification.charts · Inspect actual chart interiors and data legibility · verification · active-contract

Source: [verification.charts](../knowledge/guides/chart-interior-alignment.md)

- related_to: [guide.chart-interior-alignment](../knowledge/guides/chart-interior-alignment.md)

## verification-component-motion

verification.component-motion · Verify actual component state transitions · verification · active-contract

Source: [verification.component-motion](../knowledge/guides/component-motion-choreography-gate.md)

- related_to: [guide.component-motion-choreography-gate](../knowledge/guides/component-motion-choreography-gate.md)

## verification-components

verification.components · Verify actual component ownership, accessible behavior and open states · verification · active-contract

Source: [verification.components](../knowledge/guides/component-consistency-and-selection-gate.md)

- related_to: [guide.component-consistency-and-selection-gate](../knowledge/guides/component-consistency-and-selection-gate.md)

## verification-creative

verification.creative · Verify actual creative scene, compatibility and fallback · verification · active-contract

Source: [verification.creative](../knowledge/guides/creative-scene-selection.md)

- related_to: [guide.creative-scene-selection](../knowledge/guides/creative-scene-selection.md)

## verification-expressive

verification.expressive · Review actual motion causality, reversal and visual craft · verification · active-contract

Source: [verification.expressive](../knowledge/guides/motion-craft-and-continuity.md)

- related_to: [guide.motion-craft-and-continuity](../knowledge/guides/motion-craft-and-continuity.md)

## verification-fidelity

verification.fidelity · Verify matched source and target states · verification · active-contract

Source: [verification.fidelity](../knowledge/guides/figma-fidelity-workflow.md)

- related_to: [guide.figma-fidelity-workflow](../knowledge/guides/figma-fidelity-workflow.md)

## verification-icons

verification.icons · Review actual icon family, roles and rendered labels · verification · active-contract

Source: [verification.icons](../knowledge/guides/icon-art-direction-gate.md)

- related_to: [guide.icon-art-direction-gate](../knowledge/guides/icon-art-direction-gate.md)

## verification-monitor

verification.monitor · Verify actual run status/action semantics · verification · active-contract

Source: [verification.monitor](../knowledge/guides/task-center-run-monitor-design.md)

- related_to: [guide.task-center-run-monitor-design](../knowledge/guides/task-center-run-monitor-design.md)

## verification-navigation

verification.navigation · Verify real navigation, selection and responsive access · verification · active-contract

Source: [verification.navigation](../knowledge/guides/navigation-architecture.md)

- related_to: [guide.navigation-architecture](../knowledge/guides/navigation-architecture.md)

## verification-optical-product

verification.optical-product · Actual product optical review · verification · active-contract

Source: [verification.optical-product](../knowledge/guides/liquid-glass-optics.md)

- related_to: [study.glisse](../laboratory/examples/glisse-showcase/README.md)

## verification-product-behavior

verification.product-behavior · Actual affected product behavior, keyboard, contrast and target environment · verification · active-contract

Source: [verification.product-behavior](../knowledge/guides/browser-qa-protocol.md)


## verification-reference

verification.reference · Verify source authorization, transfer and real design result · verification · active-contract

Source: [verification.reference](../knowledge/guides/design-reference-learning-gate.md)

- related_to: [guide.design-reference-learning-gate](../knowledge/guides/design-reference-learning-gate.md)

## verification-scroll

verification.scroll · Verify actual scroll checkpoints, performance and fallback · verification · active-contract

Source: [verification.scroll](../knowledge/guides/scroll-performance-evidence.md)

- related_to: [guide.scroll-performance-evidence](../knowledge/guides/scroll-performance-evidence.md)

## verification-spacing

verification.spacing · Inspect actual spatial rhythm and browser geometry · verification · active-contract

Source: [verification.spacing](../knowledge/guides/semantic-spacing-rhythm-gate.md)

- related_to: [guide.semantic-spacing-rhythm-gate](../knowledge/guides/semantic-spacing-rhythm-gate.md)

## verification-workspace

verification.workspace · Review real cross-region behavior and task completion · verification · active-contract

Source: [verification.workspace](../knowledge/guides/product-experience-integration.md)

- related_to: [guide.product-experience-integration](../knowledge/guides/product-experience-integration.md)

