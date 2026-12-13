# Scroll-scene craft, evidence and production

## Scope and routing

Use for a confirmed or delegated Persuade / Experience direction where a story, product demonstration, portfolio, exhibition or spatial sequence benefits from progress-linked motion. Ordinary Operate / Read routes (workspaces, dashboards, forms, documentation, conversation) do not acquire a pinned stage merely because this guide exists. Preserve existing stack, behavior, native scrolling, supported devices, user authority, reduced motion, dependency/asset approval and all universal MauForma gates. This guide extends the five-stage loop, not a competing workflow.

## Decide the experience before the implementation

State audience, task, message, a one-sentence signature moment, three mood words, expected payoff and scope. Ask only for an essential unresolved fact; otherwise decide within delegated scope. Compare at least a simple static/typographic alternative and a suitable expressive alternative; choose by comprehension and interaction cost, not visual novelty. One strong signature moment per viewport; quiet surrounding content. A second heavy stage is legitimate only if separated and justified. Do not impose scroll storytelling on every site, require a large hero, or add decoration without a role.

Choose a mature reference by its **interaction shape and information sequence**, not industry. Study a real running example where accessible: first paint, local beats, reverse, mobile crop, exit seam, responsive behavior. Record transferable principles, not proprietary source, copy or assets. Build a small original working base or reproduce only authorized source within the user's workspace; verify build and representative playback before rebranding or expanding. Preserve load-bearing mechanisms while changing content, layout, identity, timing and media for the actual product. No licensed template redistribution, paid service requirement, promotional copy or automatic external dependency.

For runnable original bases and interaction-based retrieval, see [creative scene selection](creative-scene-selection.md). For full measured source observations, read [measured heuristics](measured-design-heuristics.md) only when useful.

## Direction and measured craft heuristics

A design collection's observed values are candidate starting points, not universal defaults. Calibrate to the product and locale; avoid cargo-culting sample frequencies. Use a quiet ground to support media; tinted ink and warm paper are options, not replacements for legitimate pure black/white or inherited brand colors. One dominant accent can clarify a promotional page; preserve semantic color and chart meaning. No unrelated rainbow card glows, generic purple-blue decoration, stacked gratuitous materials, or multiple competing attention effects. Purposeful gradients, translucency, clear boundaries, rounded or square geometry are all available if appropriate. Never mandate pill buttons or 28px cards; choose geometry by role and consistency.

For editorial display typography, test a fluid clamp (for example 64–104px upper bounds on wide heroes), tight display leading, more generous reading leading, locale-specific font coverage and optical breaks. A selective serif contrast or mono readout is optional, not a signature to repeat. Fit full-width wordmarks by actual font metrics and resize/font-load events, not viewport guesses. Use tabular numerals for changing metrics. Never invent evidence, prices, reviews, customers or metrics. Content with actual meaning outranks copy filler; existing title-prefix and information-necessity gates still apply.

## Media direction

Prefer authorized real photos, product renders and footage; next, generated assets if authorized and available; next, clearly labeled authorized stand-ins; otherwise a strong original type-led composition without empty grey placeholders. Do not fetch unknown scripts or mass assets without authorization. Keep approved media in project-controlled storage/CDN; avoid fragile hotlinks and preserve asset licenses, credits and provenance. A generated asset representing a real brand should be disclosed appropriately. Use separate landscape/portrait compositions when a crop would destroy the focal subject; maintain a shared crop/registration across parallax layers. Use a poster and tested video sources, suitable codecs, adaptive sizes and compression. Keep content editable and localized in content data, colors/type in scoped tokens. Do not transplant a whole app to another framework merely for an effect.

## Pattern selection and implementations

Read [engine](scroll-patterns/engine.md) only when a scroll-linked implementation needs it; select only the relevant pattern below. Snippets are implementation examples: adapt to the actual Vue/React/other lifecycle, SSR, native preferences, app scroll container, resource policy and framework. Existing animation drivers take precedence. Sample easing/timings are hypotheses to rehearse; sample subjects, numbers, durations, colors and stage lengths are not product requirements.

| Need | Pattern | Reject when |
| --- | --- | --- |
| Progress, pinning, reversible beat windows | [Engine](scroll-patterns/engine.md) | Static content or navigation would be clearer |
| Camera travel, product rotation, scrub film | [Film](scroll-patterns/film.md) | Frame memory/network budget or accessibility fails |
| Depth, spatial scene, coordinated layers | [Layers](scroll-patterns/layers.md) | Media cannot be registered or legible |
| Ordered journey, route, process | [Drawn](scroll-patterns/drawn.md) | Semantic text/diagram would communicate better |
| Short sequence of images or objects | [Reel](scroll-patterns/reel.md) | Horizontal movement hides required controls or content |
| Wordmark, editorial reveal, readout | [Type](scroll-patterns/type.md) | Typography impairs reading or localization |
| Progressive content reveal | [Reveals](scroll-patterns/reveals.md) | Content would depend on JavaScript or motion |
| Ambient hero film | [Video hero](scroll-patterns/video-hero.md) | Poster alone is better or video harms access/performance |

Optional advanced alternatives: spring-driven mesh/character deformation, WebGL shader gradient or depth scene. Use existing creative-library and visual-tech guides, require appropriate authorization, keyboard/touch equivalent where meaningful, static fallback, and resource budget. No external commercial templates are bundled.

## Engineering and performance

Name every beat as a normalized progress window with subject, purpose, hold, entry/exit, reverse behavior and fallback. Use a monotone speed-ramp mapping for scrubbed film only when narrative benefits; hold long enough to read. A single scroll driver should coordinate tracks; never nest competing smooth-scroll systems or CSS transitions on properties updated every frame. Use requestAnimationFrame when appropriate, DOM/ref writes for continuous values, framework state for discrete semantic transitions. Batch reads before writes; use observer/visibility gating, pause ambient loops in background/offscreen, cancel frames, release listeners, decoded frames, textures and video on teardown; guard SSR and route changes. Do not enable smooth scrolling or add Lenis automatically. Preserve keyboard, wheel/touch, anchor navigation, back/forward restoration and scroll-end access. Use native CSS sticky and stable viewport units only when appropriate; check ancestor scroll/overflow and sticky containment.

Frame sequences trade seeks for memory: measure decoded bytes (width × height × 4 per RGBA frame), network and frame-drop cost on actual target devices; progressive preload, bounded cache and fallback are required for heavy scenes. Compare native video, WebP frames, CSS and Canvas before choosing. One heavy visual surface per viewport by default; prefer poster-first, finite motion, readable static content and no blocking preloader. Under reduced motion default to static equivalent for large spatial travel and scrubbed scenes, with all content and outcomes accessible; only preserve gentle user-controlled motion if demonstrably appropriate. Pointer-only effects off on touch/no-hover. Never hide essential content when JS fails. Use meaningful alt, focus, semantic headings, readable contrast and pause controls where required.

## Checkpoint QA and handoff

Use the actual product and authorized test data. Capture initial paint, settled first viewport, beginning/middle/end and stage-local boundaries; for important narrative inspect every beat's fully readable hold, reverse, re-entry, fast/slow wheel and touch, sticky release, section seam, direct navigation, resize and reduced motion. Default global sample positions 0/25/50/75/100 are a baseline only, not proof of a local beat; add stops at its mapped positions. Check supported desktop/mobile, intermediate widths, text scaling, long locale strings and actual keyboard/focus. Compare baseline and post-change screenshots under matched conditions. Use existing motion rehearsal and browser QA for frame cadence, interruptions, interactions and actual backend outcomes.

Run from the project using its installed Playwright (no silent installation):

```bash
node /path/to/mauforma/verification/tools/scrollshot.mjs http://localhost:5173 ./scroll-evidence --reduced
node /path/to/mauforma/verification/tools/scrollshot.mjs http://localhost:5173 ./scroll-evidence-dense --stops 0,10,20,30,40,50,60,70,80,90,100
```

The tool also accepts a local build directory or HTML file; serve only approved output, not secrets or private workspace files. It captures viewport images and reports console/page errors, HTTP failures, broken images, video readiness, fonts, ground, horizontal overflow, reached scroll positions, identical neighbors and foreign media. Desktop/mobile reduced-motion captures are enabled with the flag. Default probes target document scrolling; nested containers, canvas semantics, actual video decoding, performance, accessibility and task paths require additional direct tests. Hash equality is a candidate (static holds can be intentional; an animated overlay can mask a stuck scene); a video offscreen/lazy-loaded may need its own probe. Review every image; never infer motion smoothness, design quality, or full functionality from this report. Do not publish private screenshots.

Repair all actual blockers and failed checkpoints; independently prioritize the three most consequential visual defects, then repeat capture. Continue if material defects remain; disclose untested or unresolved cases. Hand over actual project/run commands, evidence from first paint, signature payoff and supported narrow layout, what changed, source/asset rights and placeholders or unimplemented behavior. Do not mark VERIFIED without applicable real product evidence. A prompt-only handoff instead of code is acceptable only when requested: specify original content, tokens, layout, beats, lifecycle, authorized assets, acceptance tests and explicit gaps; do not embed third-party restricted templates or imply the prompt has been run.

For explicit full-source transfer use [source handoff](full-source-handoff.md). Use the separate performance sampler for measured frame intervals, long tasks, resource bytes and stage-local observations; see [performance evidence](scroll-performance-evidence.md).
