# Liquid Glass Optical Effects — Optional Web Material Technique

> **Scope:** A generic Web visual capability, **not** MauForma's default appearance, a UI component library, or an equivalent implementation of Apple's native rendering. Ordinary translucent and static frosted CSS materials may be selected as part of a confirmed, inherited or delegated visual language without separate opt-in. Experimental optical/dynamic refraction needs a user request, confirmed direction or specific delegated authorization. See contextual-visual-language.md. Readable, performant, degradable **real interactions come first**.

## Primary high-fidelity route: actual optical rendering

For authorized optical material, use [Glisse component reference](glisse-component-reference.md) and [the runnable Glisse showcase](../../laboratory/examples/glisse-showcase/README.md). The full MIT source is pinned locally in `resources/vendor/glisse`. React may use its mature component implementation when approved; other frameworks learn the underlying optical mechanisms without installing React. Prefer real background sampling, shape-aware edge normals, nonlinear bevel refraction, thin directional highlights, restrained tint, and optional subtle color dispersion. Select Clear/Regular by backdrop and content. Do not use strong inner bevel, thick white border, broad surface gradient, or blur as a substitute for optics. Preserve the existing component system and permission boundary. Marked readable media and arbitrary DOM are different rendering inputs. Inspect actual pixels and target-browser fallback before adopting.

## 1. Four optical layers — blur is not refraction

| Layer | Visual responsibility | Possible implementation | Parameters | Failure signs |
| --- | --- | --- | --- | --- |
| **Transmission** | Let imagery and outlines beneath the panel pass through, creating a base material | Translucent color, single tint/saturation layer | tint, alpha | Too opaque looks like a solid Card; too transparent harms foreground contrast |
| **Refraction** | Offset sampling of the **background image** so straight lines/text bend near curved edges | Displacement map + SVG feDisplacementMap in a backdrop filter (experimental); or WebGL shader | edge falloff, strength/scale, normal direction | Blur without pixel displacement is **frosting, not refraction** |
| **Specular / Fresnel-like highlight** | Nonuniform highlights imply curvature and directional light | Directional radial/linear gradients, masks/overlays; optionally shader normals/view angle | direction, intensity, falloff | Uniform bright outline is just a border; CSS gradients are **not strict Fresnel physics** |
| **Elevation** | Separate panel from backdrop and imply floating | Soft box-shadow/drop-shadow | y-offset, blur, spread, opacity | Too many strong shadows muddy surfaces and reduce contrast |

**Optional background blur:** A small backdrop-filter:blur(...) can soften visual noise, but blur is **not** one of the four layers and is not refraction. Excess blur conceals the edge bending that a refractive treatment should reveal. Never present blur alone as proof of refraction.

### Why does the background bend?

An idealized **design/rendering approximation** assigns near-zero offset to the flat center and progressively stronger X/Y sampling offsets near a rounded-rectangle boundary, with direction estimated from surface curvature and normal. This is **not a complete physical ray-tracing model or a description of Apple's proprietary renderer**.

SVG feDisplacementMap uses two channels of the in2 texture to shift horizontal and vertical sampling of source in. With xChannelSelector=R and yChannelSelector=G:

~~~text
output(x, y) = source(
  x + scale * (R(x, y) / 255 - 0.5),
  y + scale * (G(x, y) / 255 - 0.5)
)
~~~

A neutral value near 127.5 (commonly 128 in 8-bit encoding) yields approximately zero shift. Deviating from neutral increases offset. **scale multiplies map strength**: with a fixed texture, changing scale changes intensity without generating a new map; however, changing **shape, dimensions or edge slope requires regenerating the map**. Source: https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/feDisplacementMap.

## 2. Implementation paths — actual optics first

### A. Explicitly sampleable media — preferred for optical glass

Use the pinned Glisse implementation as the reference: read the appropriate section of glisse-component-reference.md, then the actual source for the selected surface. The marked same-origin/CORS-readable image, video or canvas is the sampling input. Compute edge distance and normal from actual geometry; apply a nonlinear bevel profile, weighted chromatic sampling when appropriate, controlled softness/tint and a narrow directional rim. Keep foreground text and controls in real DOM. Use Clear for a quiet readable background and Regular when more frosting is needed. Do not recreate decorative CSS that merely resembles thick plastic.

### B. Live backdrop — only with verified support

Glisse uses shape-aware SVG displacement for supported live backdrops. Inspect the pinned lens/refraction implementation rather than generating a fixed rectangular map. Canvas/SVG Filter feDisplacementMap reads xChannelSelector=R, yChannelSelector=G from in2; scale controls displacement strength. CSS.supports("backdrop-filter","url(#...)") alone **does not prove** working optical refraction. Enable this path only after observing actual refracted background pixels. In Safari/WebKit or Firefox the actual path may require explicit readable media or ordinary material. A CSS filter applied to the foreground element is not background sampling. Use on/off pixel comparisons on the actual target browser. Check resize, shape changes, unique filter identity, focus and cleanup.

### C. Compatibility — ordinary material, not fake optical glass

If no verified optical path is available or the performance budget does not permit it, choose a legible ordinary solid or restrained translucent/frosted surface. Retain content, contrast and controls. Do not reconstruct the rejected thick bevel, broad highlight, white outline or fake refraction aesthetic. Do not label a simple blur as liquid-glass optical fidelity.

Shaders cannot automatically read arbitrary pixels behind arbitrary DOM components. Budget texture size, DPR and surface area. Share source textures where possible; pause hidden rendering and release resources on unmount. Respect reduced transparency/contrast and prefers-reduced-motion. Inspect target device behavior; mark untested combinations NOT TESTED.

## 3. Component contexts and roles

| Component / context | Appropriate glass treatment | Discouraged |
| --- | --- | --- |
| Capsule Search / toolbar | Small translucent surface, edge highlight, optional mild refraction | Redrawing a real Input as Canvas and breaking IME/focus |
| Circular thumb / Button handle | Local shadow, highlight and transmission | Conveying status solely by highlight brightness |
| Player controls / floating actions | Limited focus material and elevation | Whole-screen glass covering captions or control labels |
| Notification overlay / promotional Card | Controlled translucency/blur, contrast checks over multiple backgrounds | Turning every data Card into glass and continuous GPU compositing |
| Dense form / long reading / Tables | Usually retain ordinary solid surfaces | Refracting every row or distorting backgrounds behind body text |

**Component Library First still applies:** Choose the existing Button/Select/Popover/Dialog implementation first; add material in approved theme/surface slots or outside decorative layers. Do not duplicate library internals, break native forms or interfere with overlay geometry.

## 4. Browser compatibility and graceful degradation — do not simplify

| Capability | Evidence level | Correct strategy |
| --- | --- | --- |
| Translucent surface, gradient highlight, shadow | Standard CSS primitives | Basic fallback |
| backdrop-filter:blur(...) | Broad modern-browser support, **not all versions/devices** | Optional; readable translucent or solid fallback |
| SVG feDisplacementMap for the image itself | Broadly supported | **Not proof of backdrop use** |
| backdrop-filter:url(#svgFilter) background-refraction pipeline | **Not universally guaranteed**; WebKit/Firefox compatibility risks | Experimental progressive enhancement **only after actual target-browser pixel tests** |
| WebGL shader | Controlled sampled background, GPU budget and lifecycle needed | Optional higher-fidelity route with static fallback |

Keep the readable surface until the actual optical path is available. Compare the same stripe or text backdrop, control state and viewport with refraction off and on to confirm meaningful displacement. Test each declared browser, including Chromium, Safari and Firefox where applicable, and record the exact version and tested path. Playwright WebKit can screen for differences. Verify real Safari separately when it is a target. If marked media is unreadable, unavailable or fails to load, check that the same control remains legible, focusable and operable on the ordinary surface.

Official support and issues:
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter
- https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/feDisplacementMap
- https://bugs.webkit.org/show_bug.cgi?id=245510
- https://bugs.webkit.org/show_bug.cgi?id=297770
- https://github.com/mdn/browser-compat-data/issues/24110

## 5. Accessibility, performance, safety and initial acceptance

- **Readability first:** Highlights/refraction cannot obscure titles, input values, placeholders, icons, errors or focus. Test light/dark, high contrast, and worst-case moving backgrounds. Use a more opaque content underlay if needed, rather than sacrificing text to achieve "full translucency".
- **Reduced motion:** Under prefers-reduced-motion, stop looping/pointer-following refraction; static material may remain. Removing transitions must not break business state.
- **Resource budgets:** Limit surface area, redraw frequency, Canvas texture size, DPR and SVG filter count. Pause when backgrounded/invisible; do not apply expensive filters to every nav item, row, dialog and Card by default.
- **Pointer/keyboard:** All decorative layers use pointer-events:none. Preserve semantic DOM, touch targets, overlay stacking and focus.
- **Browser/SSR stability:** Missing filter or image must never yield unreadable transparency/black; no hydration flicker. Actually test inherited library CSS layering and portals.
- **Evidence:** DEMO ONLY = example; STATIC CHECK = source; VERIFIED = tested specific target routes/browsers; NOT TESTED must **not** be recorded as compatible.

### Gate: Should glass be enabled at all?

1. Does the actual product benefit from ordinary translucent/frosted material, or specifically authorized optical glass? Choose either where appropriate; no default skin. If optical authorization is absent, retain a readable ordinary material (solid or translucent).
2. Does the component's role, size and backdrop texture support useful refraction? Skip heavy processing for flat backgrounds and dense data screens.
3. Does the established library expose surface/theme slots? Use them without recreating interaction behavior.
4. Is there a **readable ordinary-material fallback**, target browser evidence and a performance budget? If any is missing, ship the ordinary solid or frosted material described in path C. Enable the optical path once these conditions are met.
5. Can actual refraction be compared on/off on an identical backdrop, with readable content and measured costs? Inspect transmission, refraction, specular highlights and elevation independently in the actual engine; compare actual controls, captured pixels or isolated render passes without recreating a separate imitation. Inspect tint, softness, geometry and rim separately.

The only optical implementation reference is the pinned Glisse source and its runnable local showcase at laboratory/examples/glisse-showcase/README.md. Verify actual pixel displacement, rim shape and foreground readability in the target browser.

**Learning provenance:** The four-layer model and basic implementation order derive from text extracted from a user-supplied liquid-glass educational video, generalized into Web design knowledge. SVG channel formulas, CSS and browser limits are checked separately against MDN/WebKit/browser compatibility records. No user-specific screenshot or business data is included.
