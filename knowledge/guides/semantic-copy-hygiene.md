# Semantic Copy Hygiene — Necessity and Information Roles

This gate asks whether visible copy adds **real information** on every kind of Web page; it is not a recap of one project's screenshots. Operate and Read contexts commonly prioritize task and data clarity. Brand, marketing and creative contexts can preserve supporting language with a genuine narrative function.

## Title self-sufficiency — a stronger default than decorative explanation

**When a visible heading is necessary, one readable, informative heading is the normal result.** A semantic page name is not an obligation to render a large visual heading; see the information-necessity workflow below. A pretitle that paraphrases, translates, categorizes or merely introduces an already-clear heading is expendable even when the prefix has a different font, color, language or CSS class. Do not demand proof that it is "harmful" before deleting it; instead demand proof of independent information loss before keeping it. Even useful data does not justify an ornamental line above the heading: move status, sources, period, steps and mode information to the relevant control or metadata area. Approved brand/editorial narratives and genuinely necessary sections remain valid, with evidence for both meaning and placement. Gate H-S in `knowledge/guides/title-prefix-role-gate.md` applies to inherited and newly generated UI.

## Synthetic counterexamples and appropriate handling

| Fictional UI copy | Issue | Appropriate action |
| --- | --- | --- |
| `INSIGHT AREA` below a logo | No confirmed sub-brand; pure decoration | Remove; genuine official brand sub-labels are an exception |
| `Content analytics · interactive prototype` | Development-phase information leaked into product ornament | If samples really are being used, show a truthful “Demo data” state instead |
| `See the power of change` as a giant H1 | An operational user cannot identify the task | Name the actual object/task; a marketing home may retain a confirmed brand promise |
| `01 / Overview` plus a navigation item with the same meaning | Decorative index duplicates actual navigation | Keep the useful title; a real chapter index remains valid |
| `Chart retains native tooltip` | Developer implementation detail, not useful product-facing copy | Move to technical documentation or say “Hover to inspect data” only if genuinely supported |
| Every card repeats `Demo data` | Important state becomes noisy when needlessly repeated | Give a clear page-level indicator; keep local warnings where data interpretation requires them |

The examples are original, generic test scenarios, not actual user product material.

## Universal title-copy gate — inherited content is not exempt

When creating, polishing, refactoring or reviewing **any page type**, inspect both inherited and newly introduced pre-H1/hero eyebrow, overline, kicker, Chinese/English/mixed-language prefix, wide-tracking label and ornamental number. Resolve each by `keep / merge / move / delete` according to authentic navigation, identity, status, real chapter structure, incremental information or approved brand narrative. “It was there before,” a color change, or a font-size tweak does not excuse a redundant prefix.

Operational pages must not generate or retain explanatory decorative title prefixes. Learning, scientific, reading, marketing, brand and creative pages must also remove *functionless* prefixes, but actual event slogans, chapter numbers and evidenced narrative kickers are not automatically invalid. Split a line combining a genuine brand and generic functional description: preserve the identity in the brand area; remove the redundant text. Put dates, scope, sources, permission and data states near the relevant filters/charts/actions. Put necessary incremental help below the title or next to the corresponding task. See `knowledge/guides/page-header-antipatterns.md`, H-Base/H0.

## Title prefix versus real section heading: classify the relationship first

`knowledge/guides/title-prefix-role-gate.md` covers all pages and title groups (H1–H6, Card/Section/Dialog, etc.). Whether a line is a title preamble depends on its **structural relationship** to the next title—not on blue versus black, size, weight, letter spacing, language, CSS class or element tag.

Make three separate decisions: (1) find independent preceding text within each title group, including old components and defaults; (2) classify as decoration, real navigation, chapter/step, state, source, brand, independent heading or explanatory copy; (3) even if the text is valuable, decide **independently** whether it belongs in a separate pre-title line. Prefer breadcrumb, stepper, legend, status, below-title description or other appropriate role where applicable. “Meaningful copy” does not automatically justify an ornamental pretitle. Inspect actual rendering and old content.

Static and DOM scans supply **candidates only**. Agents must decide semantics. Never bulk-delete legitimate chapter headings based on appearance.

## Four tests of necessity

1. **Added value:** Would deleting the text lose navigation, identity, status, data scope, source, constraint or brand meaning? Delete words that exist solely to look “premium.”
2. **Duplicated role:** Does it repeat an H1, navigation, breadcrumb, Tab or Card heading? Actual breadcrumb terminal items may validly match a page heading.
3. **Audience:** Is it user-facing information, or a developer note, internal component implementation or Mock terminology?
4. **Page intent:** Reading pages may use chapters, marketing pages may use narrative slogans; operating pages usually need objects, tasks and actions.

Use `keep / merge / move / delete` with a short explanation where useful; do not require a formal table for every string.

## Semantic heading roles

- **Product/page identity:** Show real product names and confirmed sub-brand phrases; do not generate generic English slogans.
- **Main heading:** State the actual task, content or brand meaning. Do not arbitrarily inflate or minimize its font size; operational pages do not auto-generate pre-H1 explanatory layers.
- **Section heading:** Introduce information distinct from adjacent content. Chart headings must name actual data.
- **Supporting copy:** Clarify units, sample sizes, time zones, coverage, uncertainty, loading/permission states and other real constraints.
- **Index and breadcrumb:** Only for genuine order or navigation, never invented numbers per paragraph.
- **Bilingual/technical terms:** Retain translated or English duplicates only when the product language strategy, proper noun or a demonstrable user benefit requires them.

## Container-level content audit

Each sentence may be meaningful yet the entire container may be out of place. First classify sections as `primary/supporting/conditional/deferred/removable` under `knowledge/guides/page-density-and-content-priority.md`. A first-use tutorial need not permanently occupy a familiar task overview; a repeated feature index must not displace core workflows. Maintain a discoverable route to relocated content. **Never discard important data limitations simply to increase whitespace.**

## Verification

- Real data sources, actual states and functional guidance are useful information, not decoration to remove.
- Read actual page copy before deciding. Include historical and added content and a before/after comparison; never batch-delete from a keyword search.
- `verification/tools/audit_readability.py <src> --format json` gives review hints, not an objective verdict about decorative titles.
- Recheck rendered heading hierarchy, mixed-language content, chart sources and help copy. If not executed, report `NOT TESTED`.

Related: `knowledge/guides/typography-hierarchy.md`, `knowledge/guides/page-header-antipatterns.md`, `knowledge/guides/visual-critique-loop.md`.

## Product-facing data versus implementation identifiers
For every existing or new list, detail, filter, label and tooltip, identify the audience and the task before rendering API fields. Internal entity keys, dotted namespaces, raw enum names, UUIDs, database keys, translation keys and debug/implementation strings are not default user-facing labels. Show a meaningful localized name or available real description; do not invent explanatory data. Keep technical identifiers in copyable secondary details, debug/admin/technical workflows or other discoverable places only where the audience has a real lookup, traceability, support or engineering need. Preserve underlying IDs, API contracts, accessibility associations and routing. Technical products may legitimately expose identifiers, codes or paths as primary content; never hide required references or data integrity constraints. Review actual data and screenshots, including empty/missing descriptions.

## Information necessity before composition — page identity is not a mandatory visual header

Apply to every affected existing/new route, across all product modes, before deciding layout or styling. This extends the title-prefix review to the *main title itself*, its supporting paragraph, secondary page heading, repeated navigation actions and other explanatory chrome. Do not default to a PageHeader/heading/description component because a page template has these slots. A page with self-explanatory navigation and content can start directly with task controls or content.

### Make the decision before rendering
1. Map visible information owners: active global navigation, local tabs, breadcrumb, compact toolbar, content/record heading, controls, status and notices. Include nested layouts and inherited header components. Ask what the user needs to identify, understand, decide or do now.
2. For each title, explanatory paragraph, subtitle, shortcut and nonessential visual group, mentally remove it. What distinct task, orientation, narrative, scope, warning, source or action would be lost? Compare actual meaning, including paraphrases, translations and overlapping descriptions, not just exact strings. If nothing useful is lost, delete the visual element and reclaim its layout space, including empty wrappers, margins and repeated PageHeader slots. Shrinking, changing wording, or relocating redundant copy is not a solution.
3. If meaningful information is lost, determine whether the original position is necessary. Use a compact toolbar/current object name when sufficient, merge duplicates, and move unique clauses to the relevant task, control, data or notice. Preserve action discoverability and the actual destination. A repeated shortcut may still help when navigation is distant, hidden or context changes.
4. Preserve accessible document title, meaningful semantic heading/landmark name and route focus/announcement strategy. A visually hidden heading may be appropriate if a visible title is unnecessary; do not hide from assistive technology or remove the only meaningful orientation cue. Test direct links, reload, browser back, collapsed/mobile navigation, keyboard and screen-reader heading structure. A duplicate visual title can be useful when navigation is offscreen or the content object differs from the nav category.
5. For required warnings, privacy boundaries, safety/emergency guidance, permissions, units, sources, uncertainty, data freshness or scope, review **clause by clause**. Never remove or downplay necessary information just because it overlaps nearby text. Consolidate only when prominence, timing, scope and discoverability are preserved. Keep first-use instructions where they actually unblock the user; conditional help is not permission to hide critical information.

### Context-sensitive defaults

| Context | Default decision |
| --- | --- |
| Operate / desktop-style workbench, tabs, search, list/detail | Prefer compact orientation in navigation/toolbar and task-first content; omit standalone identity header and generic feature explanations unless removal loses value |
| Settings | Retain meaningful groups and explanations of consequences; remove restatements of control labels |
| Read / article, document, course, record detail | Keep meaningful document, object and section titles; navigation category alone often cannot identify the actual content |
| Persuade / Experience | Preserve intentional narrative, campaign headline and brand promise if they contribute to the task |
| First-use, empty, error, restricted or safety-sensitive state | Keep actionable guidance and necessary constraints, placed where needed |

### Generic examples
- Active navigation “Library” + visual “Library” + “Browse and view library items” + local “Topics” tab + “Topic learning” heading: prefer direct content after navigation if location remains unambiguous; keep the actual selected topic title.
- Active “Reports” + heading “Quarterly revenue by region” + “USD, fiscal Q3, excludes refunds”: retain the distinct analysis identity and data definition, even if the report list also has a similar label.
- Active “Install” + article H1 “Install” + “Requires version 3”: retain the article heading when it names independently readable content; preserve prerequisite.
- A paragraph mixing generic welcome with a required warning: remove only the filler, retain the warning in a visible contextual notice. Do not bury emergency or legal instructions in a tooltip.

### Evidence and verification
Run the whole-page audit (`verification/tools/audit_page_design.mjs`); its composition inventory includes `verification/tools/audit_information_necessity.mjs` candidates for page identity, active-nav/heading resemblance, adjacent or standalone introductions, explicit notices and duplicate destinations. These are review cues, not semantic conclusions: manually inspect custom headings, non-exact paraphrases, non-marked notices and hidden navigation. Do not log private visible text in audit reports. Close candidates in the existing page review; retained items must state specific information lost on removal and why their placement matters. Removed/merged intro or notice needs evidence that unique required meaning was preserved or that none existed. Record orientation, semantic structure and protected-meaning checks. No need for a decision table for every ordinary label; focus on page/header chrome and actual redundancy. Report missing states honestly.

Design rationale and further reading: Nielsen Norman Group's [Aesthetic and Minimalist Design](https://www.nngroup.com/articles/aesthetic-minimalist-design/) and [Visual Design Principles](https://www.nngroup.com/articles/principles-visual-design/); W3C [Page Titled](https://www.w3.org/WAI/WCAG22/Understanding/page-titled.html) and [Headings and Labels](https://www.w3.org/WAI/WCAG22/Understanding/headings-and-labels.html). These distinguish unnecessary visual information from meaningful orientation; they do not mandate hiding all headings.

## Local data composition and ownership
Apply the necessity test inside meaningful panels, records and components, not only around page headers. Identify the actual subject, group common field context, place legends/status/help with their semantic owner, and remove unnecessary repeated labels/technical strings while preserving conditions, direction, sources and meaningful identity. See [recursive composition](recursive-composition.md) for the combined information, spacing and boundary workflow.
