# Glisse optical and component showcase

This is MauForma's optional **React** reference using the locally pinned Glisse source (MIT, Kelvin Zhang), not a CSS imitation or Apple official library. All 23 public component families and their internal rendering code are in `../../../resources/vendor/glisse/src`; the gallery presents all 23 component families, with an independent marked-media optical calibration area. Three documented local fixes address stretched segmented controls and menus that exceed viewport bounds. Full component APIs are in the local documentation. The catalog and calibration run locally; simulated share/delete actions are explicitly labeled. The two SVG backgrounds are original calibration fixtures. No upstream wallpaper or external service is needed.

From the repository root:

```sh
cd laboratory/examples/glisse-showcase
npm install
npm run dev
```

Open http://127.0.0.1:5199. Node 20.19+ or 22.12+ for Vite 7. The demo installs only its own React/Vite dependencies; normal Skill use does not install them. It imports the vendored revision, not a floating npm Glisse version. `npm run build` builds an offline static preview; `npm run preview` serves it locally. No proprietary Apple code or assets are included.

Compare Clear/Regular and on/off refraction with the same marked media, calibration lines, lens shape, light/dark and actual component interaction. Use Safari/Chrome/Firefox on target devices. A successful build or canvas existence is not proof of optical fidelity or frame rate. Record actual captures and compare visible displacement, thin rim, transparency, text contrast, motion and fallback. Do not introduce the entire React library into Vue/Svelte/Angular or replace an existing component system without a confirmed decision. See [optics guide](../../../knowledge/guides/liquid-glass-optics.md) and [Glisse integration](../../../knowledge/guides/glisse-component-reference.md).
