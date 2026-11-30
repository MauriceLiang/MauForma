# Whole-page Design Review — Gate PG

**Scope:** New or visually polished Web pages, major design changes and recurring visual defects. For a narrow fix, inspect the affected region and neighbors, preserve approved design and report the limited scope. This is not a fixed theme, a universal radius scale, or permission to redesign unrelated routes.

## 1. Inspect execution and product before styling

- Confirm the actual loaded `SKILL.md` and references from the Agent's active skills directory (not merely a newer remote repository). Record resolved path and revision/hash when available. If an older copy or ambiguous duplicate is used, resolve it within permission before claiming updated-rule compliance. Do not claim a cause without checking the actual execution environment.
- Inspect real routes, shared shell, data, intended audience, component imports/wrappers, dependency permissions and existing tokens. Identify the primary task and inherited product decisions. Choose a coherent layout and shape language appropriate to that task.
- Capture whole-page before evidence (initial viewport and relevant scroll states) and actual control states. Review before changing components. For new pages record an actual initial implementation once rendered; do not substitute a generated mockup or claim nonexistent before evidence.

## 2. Design whole-page contracts

Apply the information-necessity removal test in semantic-copy-hygiene.md before deciding whether any standalone visual header or explanatory block is needed. Choose the layout archetype and an alternative using layout-archetype-selection.md; separate content independence from the need for a painted card shell. Record the shared content grid, shell/header alignment and intentional insets; first-screen focal task; primary/supporting/conditional/deferred content; scroll ownership and responsive reflow; semantic shape and density roles; action label and padding proportions; accessible controls and tokens. Compare the major page regions before individual component styling. Apply recursive-composition.md within each meaningful region: choose information owner, grouping, subject priority, semantic rhythm and the least sufficient visual boundary. Distinguish intentional shell widths, cards, navigation and editorial asymmetry from accidental near-alignment. Preserve safety guidance, genuine sources, essential technical data and functionality. Avoid redundant headings, unnecessary pill shapes or framing, oversized short-text actions, incoherent radius variants and empty stretched surfaces. Refer to composition-first-design.md and design-system.md.

## 3. Run the actual implementation and review

Where browser access exists, run the combined tool on the real affected route(s), not a synthetic showcase. Use the exported `auditPageDesign(page)` in existing browser tests after real interactions; CLI captures initial DOM only.

```sh
node scripts/audit_page_design.mjs --url http://localhost:3000 --width 1280 --height 900 --font 100 --out before.json --screenshot before.png
# Implement and run again on the same route/data/viewport/theme/state:
node scripts/audit_page_design.mjs --url http://localhost:3000 --width 1280 --height 900 --font 100 --out after.json --screenshot after.png
node scripts/validate_page_design_review.mjs --before before.json --after after.json --review review.json
```

Use a local evidence location; don't publish private screenshots or reports. Exit 1 means REVIEW_REQUIRED (candidates require resolution), not automatically a semantic defect. Exit 2 means NOT_AUDITED/error. Repeat at supported minimum widths, 200% text scale, long labels, theme, actual selection and expanded/keyboard states. Inspect initial viewport, scroll middle/end and open overlays including OS-native menus on the real supported platform. Full-page screenshot is supplemental; it does not prove every interaction. Capture local region crops for meaningful panels, dialogs and expanded states (or the affected region and neighbors for a scoped fix). Review both coarse layout and component detail; visual judgments cannot be delegated to geometry alone.

## 4. Close evidence, not just findings

The review JSON for each matched scope/state contains:
- `scope`, `activeSkillEvidence`, `productTask`, `layoutContract`, `shapeContract`, `actionProportions`, `wholePageEvidence`, `contentReview`, `scrollAndResponsiveEvidence`: concise actual evidence/decisions.
- `decisions`: every before/after composition candidate with exact code and paths, decision fixed or intentional, reason, evidence, plus taskNecessity for intentional. A confirmed defect must be fixed; only a specific valid design exception can remain.
- `informationNecessity`: orientationEvidence (direct entry, collapsed/mobile nav and task location), semanticStructureEvidence (document title, meaningful headings/landmarks and focus), protectedMeaningEvidence (safety/privacy/scope/source/required guidance retained or not applicable with reason). For identity/nav/intro/shortcut/notice candidates intentionally retained, add informationLoss and placementReason to the decision; fixed intro/notice candidates require preservationEvidence explaining retained unique clauses or their verified absence. A semantic check cannot be replaced by CSS shrinkage or string matching.
- `layoutSelection`: primaryPattern (open-flow, list, table, master-detail, canvas, gallery, dashboard, sequence-hierarchy, narrative, mixed, other), dataTaskEvidence, alternativeEvidence, surfaceStrategy, disclosureEvidence and implementationEvidence. For retained LOCAL_CARD_COLLECTION_REVIEW candidates add boundaryNecessity and alternativeEvidence (why a different structure or unframed gallery does not meet the actual task). Card collection metrics are inventory, not a quality score. Verify the actual rendered structure and user workflow.
- `regionalComposition`: ownershipEvidence (information scope/placement), groupingEvidence (shared context and retained data/qualifiers/sources), boundaryEvidence (open vs bounded alternative and necessary edges), rhythmEvidence (actual local gaps and reading order), localVisualEvidence (matched meaningful region/state captures), componentStateEvidence (disclosure/link/other relevant behavior or specific not-applicable reason). Regional candidates retained intentionally require the existing reason/evidence/taskNecessity; boundary candidates also require boundaryNecessity explaining why fewer cues do not suffice; fixed repeated fields or moved owner candidates require preservationEvidence. Changed disclosure candidates require behaviorEvidence. A report missing regional inventory is not current coverage.
- `forms`: form closure record defined in component-consistency-and-selection-gate.md.
- `selectionImplementations`: each after-rendered selection path (copy the exact path from forms.selectionControls), strategy component or native, sourceEvidence, openEvidence, behaviorEvidence. Component requires componentOwner and importOrPrimitiveEvidence from actual source; native requires nativeNecessity. Empty array only when actual inventory shows zero selection controls.

Evidence strings describe real artifacts and observations, not invented claims. Verify source locations and actual behavior yourself; the validator checks completeness and inventory correspondence, not truthfulness. No generic exception, unobserved route, uninspected popup or missing target state can qualify as VERIFIED. Do not treat a dependency in package.json as proof of use. No browser or inaccessible target OS means NOT TESTED/STATIC CHECK and explicit remaining scope. Run existing S0, title-prefix, overlap, interaction and accessibility checks too; this gate does not replace them.

For ambiguous shapes, compare against actual product/approved design; a genuine native picker, avatar, switch, capsule brand or intentionally equal-height workspace is not inherently defective. No forced dependency installation. Report what changed, evidence reviewed, unresolved defects and scope limitations. Preserve independent review for major work.
