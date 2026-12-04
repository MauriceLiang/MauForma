# Glisse — optional high-fidelity optical material and component reference

Source: [0kzh/glisse](https://github.com/0kzh/glisse), MIT, Copyright (c) 2026 Kelvin Zhang. The local `resources/vendor/glisse/` is based on revision `91ea5e93786588b57c952ba28add1a4192caecc0` (package 1.0.2). `resources/vendor/glisse/UPSTREAM.json` records the upstream blob hashes and the three intentional local patches; `verification/tools/validate_glisse_vendor.py` checks both. This is a third-party Apple-inspired React library, not Apple source or a new mandatory Skill. No proprietary Apple imagery or other media is bundled.

## Choice before adoption

Use only when optical glass is explicitly requested or inherited from a confirmed brief, and the actual background and product role warrant it. Do not apply it as a global skin. Retain Component Library First, existing functional controls, semantic tokens, accessibility, permission and performance constraints. Inspect [liquid-glass-optics.md](liquid-glass-optics.md) first for the decision. If the target is React and a library choice is open or confirmed, the installed Glisse package or reviewed local source may be appropriate; check the installed version and React peers. Do not silently add a dependency or replace a mature component system. Vue, Svelte, Angular, Solid and vanilla should learn the optical model and adapt native/component-library extension points, not import React to render a button. Keep normal business state, portal, focus and event ownership.

## Complete local source and selective reading

- `resources/vendor/glisse/src/index.ts` is the complete public export surface. `resources/vendor/glisse/docs/components.md` documents the APIs. Read a relevant section and corresponding component, not the entire vendor tree.
- Basic controls: Button, Checkbox, Input, SearchField, Switch, Slider, Stepper, RadioGroup, Select, Combobox; feedback: Progress, Spinner.
- Navigation and layout: SegmentedControl, TabBar, Toolbar, Sidebar, ScrollArea; overlays: Menu, ContextMenu, Dialog, Modal, Sheet; optical surface: Glass. All 23 families are available, including exported subcomponents and types.
- `resources/vendor/glisse/docs/theming.md`: tint, blur, bend, bevel depth, dispersion, zoom, rim shine, corners, semantic colors and global refraction switch. `docs/rules/` under the vendor root contains upstream glass, composition, styling and accessibility guidance. Read as upstream reference, not as authority over MauForma.
- `src/internal/optics.ts` (relative to vendor root): sample actual marked image/video/canvas textures, rounded geometry, non-linear pull, weighted RGB sampling, directional narrow rim, tint, shared source cache.
- `src/internal/lens.ts`, `refraction.ts`, `drawn.ts`: geometry, displacement maps, live backdrop capability, explicitly marked content and fallback. No assumption that WebGL reads arbitrary DOM pixels.
- `src/internal/press.ts`, `spring.ts`, `segments.tsx`: reference for future motion work; this integration does not change MauForma's general motion implementation.

## Practical optical recipe

Use a real scene (media, map, scrolling content), a unique material surface and an explicitly sampleable backdrop. For Glisse, put `data-glisse-backdrop` on actual same-origin or CORS-readable media/container in the supported relationship. Clear uses less frosting, Regular more; the actual foreground must remain legible. Let refraction communicate curvature; no thick white outlines, thick inner bevels, broad glossy gradients or stacked glass controls. Use low-amplitude color dispersion selectively. Keep shadows soft, foreground DOM crisp, and avoid decorative lens around every metric. A flat background cannot demonstrate refraction.

The upstream implementation chooses multiple paths: marked readable media can use an optical texture renderer, Chromium can use a live backdrop SVG path, and unsupported/unreadable inputs use a frost/rim or solid fallback. This is not universal arbitrary-DOM refraction. Verify target Safari, Chromium and Firefox separately; check CORS, motion/contrast/transparency preferences, resize, scrolling, overlays, context loss and hidden state. Render work only where needed. Do not claim Apple-identical rendering.

## Verification

Run the curated local preview at [laboratory/examples/glisse-showcase/README.md](../../laboratory/examples/glisse-showcase/README.md), which imports the actual pinned source and requires only optional local React/Vite dependencies. Use calibration lines and original scene, matched on/off, Clear/Regular, circle/rounded rectangle, light/dark, meaningful labels, small/large viewport. A build, a canvas or a screenshot count is not a fidelity pass. Inspect actual edge displacement, center transmission, corner geometry, narrow highlights, subtle dispersion, fallback and text contrast. Test click, keyboard, drag, focus, overlay dismissal and real state independently. On unsupported paths label the result accurately. Compare normal-speed interaction and resource usage on target hardware. Independent human visual approval remains required.

`python3 verification/tools/validate_glisse_vendor.py` verifies the exact source blob inventory and MIT license. This validates provenance, not aesthetics. The Glisse preview is the optical reference. Unsupported paths must use ordinary readable material rather than an imitation of optical glass.
