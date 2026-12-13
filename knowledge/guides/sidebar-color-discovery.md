# Sidebar Color Discovery — Inspect the Whole Page, Then Let the User Decide

> Synthetic failure: sidebar and main region lack coherent semantic color roles. Color preference requires user authority; a local palette sample is insufficient.

## Color Choice Gate — New sites, major redesigns or explicit color-direction requests

### A. Gather existing evidence first; do not re-ask answered questions

Inspect brand assets, real colors across Main/Topbar/Sidebar/Panel, logo accents, existing design tokens, dark/light variants, **previously explicit user instructions**, and screenshots. Only when the choice genuinely remains unknown and materially affects work, ask **one** question: “What color would you like as the sidebar's primary color? A name or HEX is enough; if you're undecided, I can offer two or three complete whole-page directions.”

- **Already specified for this sidebar**, such as “black sidebar,” “white navigation” or `#30414C`: apply the requirement within its stated scope. If the user chose a hue family, choose candidate tones within it. Record a fixed HEX exactly when provided.
- **Only says color looks wrong** with no desired choice: inspect product type, main UI and brand. Present 2–3 **meaningfully different whole-page palettes**, concise reasons and tradeoffs; let user select or give another color. A recommendation is **not** approved.
- **“You decide” explicitly delegates color direction:** choose a suitable scheme, record `delegated`. Delegating coding or layout alone does **not** authorize changing inherited colors. Explicitly provided colors outrank general autonomy.
- **Approved brand/design:** Continue as `inherited` or `confirmed`, without re-running the vote. Scoped bugs/functional edits do not require a complete color interview.
- **Exact user HEX:** Never covertly change the numeric HEX or hue. If contrast suffers, adjust surrounding surface, text, selected/focus colors and explain the issue. Seek explicit consent **before** changing the user's fixed value.

### B. Research real design systems; do not copy their look mechanically

Read `knowledge/guides/sidebar-color-reference-cases.md` and `resources/data/sidebar-color-directions.json`. Compare at least **two distinct methodologies** from evidence, e.g., Linear's reduced navigation noise, Carbon's distinct semantic states, Primer's sidebar/main division, shadcn's sidebar roles or Atlassian's single token source. MauForma example palettes are original concepts, **not screenshots or sampled official brand HEX values**.

When the color choice remains with the user, offer 2–3 candidates. When choosing under delegation, document the selected candidate against the same considerations:

1. **Sidebar canvas** (dark/light/neutral/user-selected) and how Main and Topbar relate to it.
2. Selected/default/hover text, icons, edges and focus contrast; where the brand accent is and **is not** used.
3. Which candidate suits the actual product type, why, and its long-session tradeoffs.
4. Coordination with dark/light modes and chart data colors; not merely a sidebar color swatch.

**Required principle:** Compare the **sidebar in the entire page**, not five isolated sidebar images. `laboratory/diagnostics/sidebar-color-preview.html` contains five *original fictional full-workbench* directions as references, but usually show real users only 2–3 relevant options.

### C. User approval and actual implementation

- For an open user decision, present the recommended option, the alternatives and their tradeoffs. Update the proposal with the user's selected name, HEX or reference.
- **Agent recommendation is not user confirmation.** Record the user's response or the existing delegation as the decision source.
- Save project decision as `design-system/sidebar-color-decision.json` using `resources/schemas/sidebar-color-decision.schema.json`. While `status=pending`, a palette has **not** been approved; never apply it as the final site theme.
- After selection record `status=approved`, `source=confirmed`, selected candidate/custom value and the user's actual words. Explicit delegation permits `delegated`; previously approved retained setup can be `inherited`. Never invent a user quotation.
- Integrate through existing theme variables or unified `MASTER`—do not establish a detached second brand palette for the sidebar. Sidebar may have separate semantic roles but derives from the same project theme.
- Inspect **Sidebar ↔ Topbar ↔ Main ↔ Card ↔ Chart** together for temperature, surface hierarchy, boundary transitions, text contrast and chart-series meaning. A lone sidebar edit with other pages untouched is **not** proof of site-wide coordination.
- Review actual wide/narrow browser rendering, light/dark, hover/selected/focus, contrast and 200% text zoom. Static color-value checks **cannot establish visual quality or page-wide harmony**.

## What if the user's requested color is hard to read?

For example, a pure-yellow sidebar is **still the user's specified color**, not permission to silently replace it with dark navy. Offer yellow with dark text and suitable main-region colors and test contrast. If the user additionally requests white on pale yellow and contrast fails, clearly state the conflict: propose retaining yellow while changing text, or getting approval for a darker selected state. Do not override an explicit choice or call an illegible theme verified.

## Decision authority

- **User:** Owns the desired primary color and allowed overall aesthetic.
- **Agent:** Recommends, explains tradeoffs, coordinates accessibility, produces tokens and verifies.
- If the user rejects the Agent's favorite, adapt the whole page to the **user's** direction; do not refuse on “designer taste.”
- Ask only one blocking color question when necessary. Without explicit color authorization, continue layout/structure/component work not dependent on a palette instead of repeatedly surveying the user. **Never promote a recommended example palette into the final theme without approval.**

Sample dialog: `laboratory/examples/sidebar-color-discovery-dialogues.md`; record and validate with `verification/tools/validate_sidebar_color_decision.py`.
