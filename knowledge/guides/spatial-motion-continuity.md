# Spatial and motion continuity — design the relationship before the transition

For material route, detail drill-in/return, layout and theme changes, use with motion-craft-and-continuity.md, motion consent and component choreography. Do not animate every route or introduce an engine automatically.

## 1. Discover relationships before choosing effects

Inspect actual routes, persistent layout, selected entity IDs and data scope, component ownership, async states, history, focus and scroll. For important transitions map both directions from real source and captures. Equal names, icons, colors or indexes do not establish identity.

Create a compact visual continuity graph using laboratory/fixtures/continuity-graph.example.json and verification/tools/validate_continuity_graph.py. Record concrete endpoints (selector, stable semantic identity and coordinate space), relationship, treatment and reason for meaningful subjects/actions, not every DOM node. If a route has no legitimate reverse (e.g. an expired flow), record reverseNotApplicableReason rather than invent navigation. Unique entity/scope/role/instance identity on both sides is required for shared elements. Missing/offscreen/virtualized source or direct navigation falls back, never invents a ghost.

| Relation | Treatment | Reject |
|---|---|---|
| Persistent shell or anchor | Keep mounted node, geometry and focus; update only relevant state | Header/sidebar replaying entry on every route |
| Same object and scope | Shared media/shape geometry, position-only title, container transform | Morphing different records/accounts as one object |
| Related context | Local replacement/crossfade with correct labels and scope | Fake intermediate numbers or mixed units |
| Departing/arriving | Coordinated local exit/entry with meaningful origin | Blank screens, inert overlays, serial waits |
| Unrelated | Stable shell, instant swap or modest local transition | Forced identity match or fullscreen spectacle |

List→detail: preserve list filter, scroll, selection; link clicked entity to detail media, move title without stretching glyphs, introduce related context. Return restores source position/focus if present. Pending/error must reflect actual state. Sibling tabs preserve shell/shared controls. Canvas/3D: retain selected subject and coordinates, interpolate viewpoint only where useful; offer reset/keyboard alternative.

## 2. Positive vocabulary

| Mechanism | Role | Constraint |
|---|---|---|
| Shared element | Same object's media/mark/title across views | Unique identity, measured endpoints |
| Container transform | Compact object expands into its real detail | Separate surface and text |
| Layout morph | Related regions rearrange | Measure visible geometry before commit |
| Persistent shell | Common chrome stays mounted | No route-key on entire shell |
| Indicator travel | Navigation follows actual route | One highlight, independent focus |
| Content handoff | Related facts/actions replace locally | Preserve source/units/meaning |
| Staggered choreography | Subject leads supporting context | Overlap beats; never delay actual action |
| Directional transition | Hierarchy/history direction | Back/forward semantics and locale |
| Mask reveal | Reveal meaningful local region | Do not clip focus/controls |
| Theme transition | Coordinated semantic color roles | Stable geometry and intermediate contrast |
| Camera transition | Same spatial subject/viewpoint | Coordinate/selection preservation, bounded cost |
| Interruptible transition | Latest intent wins | Retarget visible state; no stale commit |

Plan relationships before motion even when intensity unresolved; no expressive/fullscreen effects without existing authorization. Instant swap is valid. Starting points, not universal targets: selection 120–220ms; spatial handoff 220–420ms; overlapping local entry/exit. Ease-out arrival, ease-in departure, balanced shared motion. True velocity inheritance requires velocity tracking; position continuity alone is not velocity continuity.

## 3. Implementation and lifecycle

- Same-document View Transitions: check support; commit real DOM in the update callback and await the framework render boundary. Use a unique `view-transition-name` per entity/role/instance and avoid whole-shell snapshot animation. Handle skipped/rejected `ready` and `finished` promises. Cross-document transitions require supported same-origin navigation and opt-in on both documents. Keep the underlying link usable, including when scripting is unavailable. Assign a shared name only when the two endpoints represent the same entity in the same scope. Snapshot transitions offer a bounded handoff. Use persistent FLIP for retargetable geometry or commit immediately when no suitable visual handoff is available.
- Motion layout/layoutId: keep shared layout group mounted, scope IDs to entity/role, coordinate presence/exit, use installed framework/version APIs. One engine owns each transform.
- FLIP: capture current visible rectangle before cancelling in-flight animation, commit real state, measure destination, invert from visible position, animate to identity. Dedicated visual wrapper avoids transform conflicts. Text moves position-only or hands off locally; no stretched glyphs. Batch reads/writes; clean temporary styles. A restarted cubic curve does not inherit velocity.
- For the [rectangle spring adapter](../../resources/implementations/motion/rect-transition.mjs), use the same viewport coordinate system at both ends and one top-left transform wrapper. If either endpoint is missing or has unusable geometry, release the old frame and leave the committed layout visible. Browser evidence records rendered rectangles and sample timestamps on both sides of retargeting. Finite-difference velocity describes each sampled interval, while the spring reports its instantaneous velocity at retarget.
- Coordinator: latest intent wins; navigation/data/focus must not wait for animation. A→B→C→A, back/forward, stale async result, resize, scroll, unmount, hidden tab and preference changes cancel/rebase/settle. Epoch guards prevent stale callbacks clearing newer effects. Deep links, loading/error, scroll/focus restoration work without motion. Never create interactive duplicate DOM or duplicate IDs in ghosts.
- Theme: use [Theme Design](theme-design.md#6-css-integration) for preference precedence and token integration. Update semantic tokens on the same nodes. Keep geometry, data and focus stable. Transition relevant paint properties only or use an authorized, verified snapshot reveal. Inspect intermediate text, icon, chart and control contrast. Update contrast-sensitive pairs atomically when interpolated values would become unreadable. Respect live reduced-motion changes. An immediate token switch is valid.

## 4. Independent learning

Scrolltide Visor/Glacier demonstrate shared navigation identity; NAÏADE/SELENE coordinate subject and context along common progress; Otis demonstrates measured input and spring release; Drop a Line uses reversible reveal. See advanced-design-craft.md for source synthesis. These are local/single-page transitions, not a complete route coordinator. Do not copy restricted source/assets. The graph and route study are original MauForma work.

## 5. Evidence and acceptance

For material route/subject/theme work save graph and evidence in target workspace. Run python3 verification/tools/validate_continuity_graph.py path/to/graph.json. Contract validation cannot infer true identity or certify rendering. Use actual product source and captures; a reference study is not product performance evidence.

Inspect source/early/mid/late/settled frames, 1x playback, history return, A→B→C→A, interruption near 30/70%, reduced motion before/during, narrow/short viewport, theme, missing source fallback and cleanup. Check shared path, shell, one indicator, crisp text, input response, data/history/scroll/focus and wrong identity isolation. Capture via motion_rehearsal.mjs; distinguish screenshot and rAF clocks. Repair and recapture; independent review and device performance remain separate.

Serve the repository root and open [the same-document study](../../laboratory/examples/design-studies/continuity/index.html). The [rectangle transition](../../resources/implementations/motion/rect-transition.mjs) reuses the scalar spring for the shared illustration's geometry. It captures the visible rectangle and current velocity in viewport coordinates before each route commit. Text and navigation feedback retain their own short WAAPI transitions. Resizing or disabling motion releases the temporary transform. The Chromium test samples movement across successive frames and checks the speed carried into the retargeted spring.

Use the [two-document study](../../laboratory/examples/design-studies/continuity/documents/index.html) for native navigation. Serve it over HTTP and open the field optic using the link, then try Back, Forward and a direct URL. Both documents opt into the effect and assign a shared name to the same accession. Reduced motion preserves ordinary navigation. Run `node tests/cross_document_browser_smoke.mjs` with the repository's browser QA environment to collect Chromium navigation evidence. Check support and effects on the target browser. [Chrome documentation](https://developer.chrome.com/docs/web-platform/view-transitions/cross-document), [WebKit documentation](https://webkit.org/blog/16967/two-lines-of-cross-document-view-transitions-code-you-can-use-on-every-website-today/)
