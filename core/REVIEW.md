# Review the working product

Use the affected route with representative content. For an audit, report findings without editing. If checks were deferred, leave their status open. When browser access is unavailable, describe what source establishes and what remains unknown.

## Replay the failure

Start with the consequence. A slow-looking payment control with two receipts needs [transaction reconciliation](../knowledge/guides/entry-and-commit.md#reconcile-a-repeated-or-uncertain-action) before motion tuning. A slider whose result scrolls off screen needs [a visible preview](../knowledge/guides/art-direction-critique.md#keep-the-live-result-in-view) before changing its easing.

For implementation, retain the failing frame or interaction trace. Name one observation that would show the problem is fixed. Change the cause and replay with identical data, viewport, zoom and input. Inspect the settled frame, the moment of input and the return or recovery. Try one nearby size or difficult record to catch a fix specific to the original screenshot. Rework again if the failure persists or the change hides another necessary detail.

For live editing, call `auditLivePreview(page, {control, result})` from [the optional browser check](../verification/tools/audit_live_preview.mjs) immediately after input, before moving the viewport. Target the changing detail and verify its actual value separately. Review clipping candidates visually. Geometry cannot establish salience, occlusion by other layers or a correct result.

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

## Try to disprove the design

For broad work compare one prediction from [the design choice](DESIGN.md#resolve-a-close-call) with the rendered result. On an existing page derive the expected outcome from the task first. Use the cheapest observation that could change the decision.

| Doubt | Experiment | Return to the real page |
| --- | --- | --- |
| The main subject disappears | View the first viewport at quarter scale or blur it. Locate the strongest mass before reading. | If navigation dominates, compare its weight with the actual object. Preserve urgent warnings even when visually louder. |
| State relies on hue | Compare the selected, failed and unavailable states in grayscale. | Confirm text, shape, focus and accessible names. Measure contrast separately. |
| The design feels interchangeable | Mentally hide the logo. Trace one meaningful alignment, crop or interaction back to the subject. | Retain inherited identity. Change a generic arrangement only if a concrete alternative improves the task. |
| Decoration masks weak grouping | Temporarily disable a suspect fill or shadow in an isolated preview. | Restore it before testing. Keep it if ownership, elevation or contrast depends on it. |
| A polish pass introduced friction | Replay a frequent task with keyboard and pointer, including an interruption. | Compare lost context, extra actions and recovery with the baseline. Preserve the simpler path. |

Use the optional [offline comparison viewer](../laboratory/diagnostics/sightline.html) with authorized local PNG/JPEG captures. Match route, viewport, pixel ratio, data, theme, scroll and focus first. A size match alone proves nothing. Never upload captures. If no viewer is available, inspect the originals.

For a consequential change compare the same state again plus one neighboring state that might regress. Keep the repair if the predicted improvement is visible and the protected behavior still works. Otherwise narrow or revert your own change. In review-only work describe the experiment and smallest repair without editing. Report remaining uncertainty. For maintenance, [triage recorded feedback](../verification/evaluation/README.md#triage-product-feedback) outside ordinary delivery.

### Check a protected image region

For a prominent image, inspect the actual selected source at each breakpoint. Mark the important detail in source coordinates before checking the layout. Divide its left edge and width by the source width, and its top edge and height by the source height. Use the resulting fractions in that order as x, y, width, height. Recompute them when a picture source changes composition.

For example, on the local laboratory server this checks the lantern and tower against the mobile crop and foreground. Replace the route, selectors and bounds for the project.

```sh
node verification/tools/audit_image_framing.mjs --url http://127.0.0.1:8000/laboratory/examples/tide/ \
  --image '.coast img' --region 0.8692,0.1162,0.0268,0.1582 --avoid 'nav,.brand,#bay,.measure' \
  --width 320 --height 900 --font 200 --screenshot /tmp/framing.png
```

Use `auditImageFraming(page,{image,region,avoid})` after settling a real state in Playwright. Pick one visible `img` and name the foreground elements that must stay clear. Check their inventory. The visible fraction measures crop within the image and clipping ancestors. Review intersections separately for actual stacking and contrast. The tool does not judge aesthetics, scrolling into view, CSS backgrounds, masks or canvas. Exit 1 requests inspection. Exit 2 means the check could not run. Verify the static and unavailable states manually, including the first action.

### Check the words in context

For a generic result, [review the first action and its wording](../knowledge/guides/art-direction-critique.md#write-for-the-moment). The page composition audit flags repeated vague links to different destinations as `AMBIGUOUS_LINK_LABEL_REVIEW`. Tab to each link and check the visible object and accessible name. Keep consistent labels when their contexts distinguish them. Otherwise name the actual destinations. Open the links only within scope. An empty report cannot establish good copy.

When columns stack, ask what each orphaned value means without the header. Preserve units and add local labels if two readings could be confused. Retest at narrow width with the longest realistic result and a warning.

## Inspect the whole page

Read a full-page capture at the widest supported working width, then check both sides of the column transition, narrow layout and enlarged text. Trace headings, values, actions and the next section down the page. Compare collapsed and expanded content. Check for a stranded half-row before a full-width block, deep gaps below shorter peers, detached actions, inconsistent field alignment and awkward short final lines in the actual language. Keep natural wrapping and complete text.

Use the page composition candidates from `audit_rendered_layout.mjs` to locate examples. For each consequential gap, identify what the space supports or compare a regrouped version. Verify the same data and open state after changes. Report a concrete location, effect and retained reason or repair. Geometry alone cannot establish intent.

## Inspect equivalent components

Open the actual menu, sheet or picker. Check that the surface belongs to the same theme as its trigger even when mounted outside the page root. Compare two instances of one variant in different regions, then use keyboard and touch. Verify the effect on the edited object before polishing the control. Sample a reversal and check focus after closing.

`audit_form_controls.mjs` flags visible checkboxes, radios and ranges that may retain platform paint. Inspect the actual rendering. Hidden semantic inputs and forced-color fallbacks serve accessibility. Use the same `data-mf-variant` on equivalent size and role instances in a fixture to compare their shapes across groups. A difference is a review candidate. Never flatten deliberate hierarchy or infer component reuse from matching CSS.

## Apply the relevant checks

Tools live in [verification/tools](../verification/tools). Use actual product artifacts and the tool's supported inputs. A scanner can surface candidates. Resolve their meaning in context.

- **S0** — Inspect selected, hover and active surfaces, including borders, pseudo-elements, gradients and shadows. Separate meaningful external indicators with visible space. Use `audit_surface_edges.mjs`.
- **H-Base / H0 and H-S** — Review [heading roles](../knowledge/guides/title-prefix-role-gate.md) and [page headers](../knowledge/guides/page-header-antipatterns.md) at every level. Keep, merge, move, split or delete by meaning. Document the information lost by removal and why it must precede the heading. Preserve true breadcrumbs and step context. Use `audit_title_prefixes.mjs` and `validate_title_prefix_review.mjs`.
- **LO** — Check [overlap and legibility](../knowledge/guides/visual-overlap-and-legibility-gate.md), the last reachable item, narrow view and zoom. Use `audit_label_collisions.mjs` and `audit_rendered_layout.mjs`.
- **C4–C6 and PG** — Follow the actual source component into its rendered state. Open controls and operate them with keyboard and pointer. A closed trigger cannot certify its menu. For forms use `audit_form_controls.mjs` and `validate_form_control_review.mjs`. For broad design use `audit_page_design.mjs` and `validate_page_design_review.mjs`.
- **State and motion** — Reproduce the real failure, retry or reversal. Check final state, history, focus and reduced motion. Use `motion_rehearsal.mjs` for transition issues. Assess [shared identity](../knowledge/guides/spatial-motion-continuity.md) from the moving object across the interruption. For optical surfaces inspect actual background displacement and the unsupported fallback.

Report only observed results, with the route, state, environment and evidence needed to reproduce a material finding. Keep private files in the authorized workspace. Visual preference alone is insufficient grounds for a blocking defect.
