# Review the working product

Use the affected route with representative content. For an audit, report findings without editing. If checks were deferred, leave their status open. When browser access is unavailable, describe what source establishes and what remains unknown.

## Look before measuring

Read the screen once without the brief. Name the first thing you notice, the action it suggests and the evidence that it worked. Compare those with the intended task. Inspect the actual narrow layout and the most difficult state, such as a long localized name, a partly failed request or an interrupted transition.

| Observation | Distinguish between | First change to consider |
| --- | --- | --- |
| Everything looks equally loud | Competing content and excessive contrast | Remove duplicate explanations, then quiet secondary actions |
| The page feels generic | An interchangeable composition and an inherited brand constraint | Let an actual product object determine scale, crop or alignment |
| Controls look polished but feel slow | Unnecessary navigation and delayed feedback | Keep the next action beside its result, show truthful progress |
| Comfortable on desktop, unusable on a phone | Overwide document and intentional local overflow | Measure against the configured viewport, then isolate scrolling to the object that needs it |
| A return or reversal feels like starting over | Lost state and discontinuous motion | Restore identity, selection and focus before tuning easing |

Choose the highest-impact cause. With edit authority, change its owner and compare the same state again. Reopen affected checks when the source, data, environment or assumptions change. Stop when the task works, the hierarchy is clear and remaining changes are subjective alternatives. If an attempt reproduces the same failure, change the diagnosis before repeating it.

## Inspect the whole page

Read a full-page capture at the widest supported working width, then check both sides of the column transition, narrow layout and enlarged text. Trace headings, values, actions and the next section down the page. Compare collapsed and expanded content. Check for a stranded half-row before a full-width block, deep gaps below shorter peers, detached actions, inconsistent field alignment and awkward short final lines in the actual language. Keep natural wrapping and complete text.

Use the page composition candidates from `audit_rendered_layout.mjs` to locate examples. For each consequential gap, identify what the space supports or compare a regrouped version. Verify the same data and open state after changes. Report a concrete location, effect and retained reason or repair. Geometry alone cannot establish intent.

## Apply the relevant checks

Tools live in [verification/tools](../verification/tools). Use actual product artifacts and the tool's supported inputs. A scanner can surface candidates. Resolve their meaning in context.

- **S0** — Inspect selected, hover and active surfaces, including borders, pseudo-elements, gradients and shadows. Separate meaningful external indicators with visible space. Use `audit_surface_edges.mjs`.
- **H-Base / H0 and H-S** — Review [heading roles](../knowledge/guides/title-prefix-role-gate.md) and [page headers](../knowledge/guides/page-header-antipatterns.md) at every level. Keep, merge, move, split or delete by meaning. Document the information lost by removal and why it must precede the heading. Preserve true breadcrumbs and step context. Use `audit_title_prefixes.mjs` and `validate_title_prefix_review.mjs`.
- **LO** — Check [overlap and legibility](../knowledge/guides/visual-overlap-and-legibility-gate.md), the last reachable item, narrow view and zoom. Use `audit_label_collisions.mjs` and `audit_rendered_layout.mjs`.
- **C4–C6 and PG** — Follow the actual source component into its rendered state. Open controls and operate them with keyboard and pointer. A closed trigger cannot certify its menu. For forms use `audit_form_controls.mjs` and `validate_form_control_review.mjs`. For broad design use `audit_page_design.mjs` and `validate_page_design_review.mjs`.
- **State and motion** — Reproduce the real failure, retry or reversal. Check final state, history, focus and reduced motion. Use `motion_rehearsal.mjs` for transition issues. Assess [shared identity](../knowledge/guides/spatial-motion-continuity.md) from the moving object across the interruption. For optical surfaces inspect actual background displacement and the unsupported fallback.

Report only observed results, with the route, state, environment and evidence needed to reproduce a material finding. Keep private files in the authorized workspace. Visual preference alone is insufficient grounds for a blocking defect.
