# Proactive Visual Defect Discovery Gate — Vague UI Improvement Requires Finding Existing Problems

When the user asks to polish or improve a page, inspect its existing states, rank evidenced defects and repair the most important ones within the requested scope. Preserve approved brand, data and motion decisions.

## Diagnose UX causes before visual decoration

Check the [product type and real user task](product-experience-routing-gate.md) first. A missing primary task or unusable navigation outranks surface styling. Use [progressive refinement](progressive-visual-refinement-gate.md) for structural diagnosis and agree on scope before expanding an isolated repair.

## Gate D0 — Let task semantics select the work mode

| Request | Action |
| --- | --- |
| General visual polish | Diagnose, prioritize, repair and verify the actual page, including inherited defects. |
| One known visual issue | Reproduce it, assess the neighboring region, repair and check regressions. |
| Functional bug | Fix the affected behavior and check the relevant UI states. |
| Review only | Diagnose, rank and report without editing. |
| No accessible running page | Inspect source and any provided screenshots. Record the missing runtime coverage. |

## Gate D1 — Inspect the real page before designing

Inspect affected routes, actual states, mid-page content and the scroll end. Rank up to three evidenced risks by severity and effect on the user's task. Record the route, issue, cause hypothesis, evidence, impact, proposed fix and how to verify it.

| Inspect | Evidence and action |
| --- | --- |
| Spacing and readable labels | Look for independent surfaces touching, obscured text and small overlapping pills missed by panel scanners. Check row and column gaps on the parent layout. Use [visual overlap guidance](visual-overlap-and-legibility-gate.md). |
| Text and hierarchy | Inspect low contrast, scan priority, chart labels and inherited and new pre-title lines across H1–H6 and custom headings. Determine their role before keeping, merging, moving, splitting or deleting. See [title roles](title-prefix-role-gate.md) and [heading hierarchy H-Base/H0](page-header-antipatterns.md). |
| Surfaces and accents | Inspect nested frames, oversized placeholders and new and existing single-edge strips including pseudo-elements, inset shadows and gradients. Protect meaningful focus and data marks. See the [surface edge rule](surface-edge-accent-gate.md). |
| Expanded controls | Check actual open Select, Combobox, Menu and Dialog states, ownership, theme, focus and positioning. OS-owned popups require platform evidence. See [component consistency](component-consistency-and-selection-gate.md). |
| Icons, color and behavior | Check icon meaning, visual weight, semantic color and approved palette. Exercise real focus, loading, empty, error and selected states, narrow layouts, text zoom and scroll reachability. |

## Gate D2 — Discover inherited failures and protect good existing behavior

Use baseline-free discovery and matched before/after comparisons together.

- Run `node verification/tools/audit_existing_visual_defects.mjs --url <current-page> --out /tmp/visual-audit.json` to flag accidental contact in block flow, Grid/Flex and simple transparent wrappers. Determine whether surfaces are independent or intentionally connected before changing gaps.
- Preserve verified spacing with the [before/after spacing contract](spacing-regression-protection-gate.md). Use `audit_spacing_rhythm.mjs --contract ...` when the product declares semantic gap roles. Accidental contact already present in the baseline still needs diagnosis.
- Use `audit_title_prefixes.mjs` for heading candidates, `audit_label_collisions.mjs` for small overlaps and `audit_control_consistency.mjs` for mixed controls. Check actual copy, border and computed styles, popup ownership and pixels. Geometry alone cannot decide title roles, legitimate accents or OS menu behavior.
- Inspect frameless, sticky, canvas, portal, animation and scroll states that DOM scans can miss. If evidence is insufficient, record `NOT AUDITED` and identify the blind spot. Use screenshots and source where available.

## Gate D3 — Close the loop by actually fixing defects

1. Confirm a location and plausible root cause for each priority issue. Apply an authorized fix to the actual page. For spacing, repair the layout relationship first and keep deliberately connected regions intact.
2. Reopen the same route with matched data, viewport and interaction state. Inspect prior title clutter, attached decorative strips and obscured labels in the affected page, including inherited instances outside the changed selector.
3. Check responsiveness, 200% text zoom, changed states and access to the end of the actual scroller.
4. Record `FOUND → FIXED → VERIFIED`, `FOUND → UNFIXED(reason)` or `NOT AUDITED(reason)`. Running a script alone is insufficient. A synthetic smoke test establishes evidence for its fixture.

## Gate D4 — Scope and privacy

- Do not infer source ownership from supplied screenshots. Keep private originals, crops, identifiable content, URLs and captures out of the repository and public CI unless explicitly approved. Prefer abstract geometry in scanner output.
- Adapt density, media and composition to the actual product. Gaps follow semantic relationships. A connected surface may intentionally have zero gap.

## Execution checks

Check the [critique loop](visual-critique-loop.md) and [browser protocol](browser-qa-protocol.md) for evidence. The trigger fixtures `resources/data/proactive-audit-trigger-cases.json` and `verification/tools/validate_proactive_audit.py` test intent routing. `tests/existing_visual_defect_browser_smoke.mjs` uses a synthetic page.
