# Unified research laboratory

Run from the repository root:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/laboratory/. It indexes existing static studies and diagnostics without copying or bundling them. The Glisse lab uses its separate local Vite service at http://127.0.0.1:5199; see [startup](examples/glisse-showcase/README.md). No placeholder pretends to be rendered glass. All current generic motion experiments remain diagnostics, not curated production motion. The rejected plastic-glass demo is absent.

Each entry has an actual repository path, type, launch method, and review status. CI validates paths and interaction of this entrypoint. For aesthetic promotion use actual target-device evidence, a matched baseline and independent review. Do not turn a catalog screenshot or headless smoke run into a claim of real-device quality.

## Explore by capability

Start with [original design studies](examples/design-studies/README.md), [shared-subject continuity](examples/design-studies/continuity/index.html), [cross-document transitions](examples/design-studies/continuity/documents/index.html), [creative scenes](examples/creative-scenes/README.md) or [Glisse](examples/glisse-showcase/README.md). The [capability guide](../docs/CAPABILITIES.md) explains their roles; the [evaluation protocol](../verification/evaluation/README.md) distinguishes example regression from real product acceptance and independent comparison.

## Reviewing the laboratory with MauForma

Run `node tests/laboratory_quality_browser_smoke.mjs` after installing the repository's Playwright dependencies. It captures the catalog, gallery, artwork dialog, studio, queue, observation, duty and screenshot comparison states at 1440 px, 390 px and 320 px with enlarged text. Inspect the screenshots and unmodified audit reports in `quality-browser-artifacts/`, including the middle and end of scrollable views. CI also runs the interaction tests for these pages.

- Check the catalog's single review note per group and the bottom return link after a long result list. Validate both the descriptive names and legacy terms in search.
- In the gallery, follow the same print through sorting, enlargement and keyboard return. In the studio, compare paper, single inks, registration marks and the reopened export. The three queue rows share column headings and rules by design.
- In Soundings, compare the selected hour with the curve and table. The station name identifies the chart, the date belongs beside the time control, and duty retains the missing-data and deviation rules. Keep the simulated-data warning visible.
- In Sightline, retain local-file privacy information, mismatch guidance and a keyboard path to the divider. Compare the two image bounds after changing the text size.

The coastal scene and Refraction illustration are generated artwork. The scene is atmospheric and the chart uses simulated hourly readings. Refraction uses an embedded WebP in `examples/press/refraction.js` so local files and downloaded SVGs can render offline. SVG filters separate the blue and vermilion plates for preview. The export includes the raster source even for a single plate. Use this mixed-format export for screen proofing.
