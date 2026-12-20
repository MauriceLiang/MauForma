# Preserve content across output formats

Use for localization, durable previews, print, export and brand assets. [Type hierarchy](typography-hierarchy.md) covers reading priority on the screen.

## Fonts and language

Use actual names, numbers and multilingual strings in layout checks. Set language and direction on runs where needed. Preserve grapheme clusters and isolate mixed directional fragments. Verify licensed font coverage, script-specific fallback families, missing glyphs and shaping with the target text. Check the fallback before the custom face loads, with the font blocked and after it resolves. Retain legible line height and allow expansion under zoom. Avoid substituting or transliterating meaningful characters to make a line fit.

## Preview the delivered representation

Render previews with the same renderer, content version, substitutions and output constraints as delivery. Separate editing affordances from the reading experience. Keep an obvious way to return to the same position without publishing. For messages test subject, recipient, missing optional values, long content, links and plain text. For an application icon derive a simplified silhouette from authorized artwork. Check contrast, recognition and cropping at the actual small icon sizes, including light and dark browser chrome.

## Print and export

Define the selected records, columns, units, filters and timestamp before export. Check supported paper size, orientation, margins and printable width. Remove interactive chrome, undo scroll-container clipping, wrap long cells and repeat table headers using semantic table sections. Keep short rows together when possible and allow oversized records to break with continued context. If a table is too wide, split it into labeled groups with repeated record keys or offer a landscape layout. Do not silently omit columns or shrink text below readable sizes.

Inspect the first, middle and final pages in actual print preview or the generated artifact. Compare record counts and totals with the source. Test long translations, images still loading, missing fonts and monochrome output.

## Allocate space for completion after export

Separate values populated at export from areas a recipient must complete later. Label each writable area with its purpose and associated record. Reserve physical room for handwriting, approval marks or stamps where required. Keep the label, blank area and identifying context together through pagination. Express blank, unavailable and intentionally redacted data distinctly. Check the output at actual scale with realistic long values and a page break immediately before the completion area.

## Share a file or link intentionally

Preview what will leave the application, who can access it and whether the result is a snapshot or a live view. Use the documented access scope and expiry. Distinguish file creation, download initiation, clipboard success and a recipient opening a link. When the platform action is unsupported or canceled, retain the prepared content and offer a permitted manual alternative. Test access with an eligible second viewer and an expired link.

## Copy the intended representation

Derive the clipboard payload from the same source identity and revision as the active view. Decide whether the action copies a displayed value, a machine-readable value or a full source block. Label the difference. Exclude hidden variants, prompts, line numbers and decorative markup from reusable source. Keep meaningful indentation, Unicode and line breaks.

Write only on an explicit action. Tie success to the actual write and the initiating control. On failure keep the content selectable and offer manual copying. Paste into a plain-text target and compare the result, including after a rapid view change.

## Keep a live preview faithful

Use one editable draft and derive every preview from its current revision. Keep local viewport and inspection settings separate from the shared content. A change in any editor should update all visible representations without resetting other controls, moving the caret or multiplying history entries.

Keep keystrokes responsive. Coalesce expensive rendering, ignore late results for older revisions and mark a pending preview when a delay is visible. Label invalid draft values and distinguish the last valid preview from current input. Check reset, undo and export after changing a parameter.

## Make downloads verifiable

Freeze the requested selection and format at the start of generation. Explain whether later edits will be included. Match the file extension, content type, encoding and actual bytes. Preserve identifiers and meaningful precision in structured data. Keep generated content scoped to its intended user.

Distinguish generation, readiness, download initiation and verified use. Provide recovery for expiration and partial preparation. Release temporary resources after use. Open a representative result in its intended reader and compare boundary records and non-ASCII text with the source.

## Preserve dynamic content across variants

Parse both versions with the actual template grammar. Compare required names, types and occurrence rules within each applicable branch. Allow reordering and locale-specific plural forms. Distinguish escaped literals from substitutions. Flag missing, unexpected or malformed references next to the affected variant and identify the source token.

Keep source and target revisions together. Show a safe preview using representative values. Distinguish a draft warning from a release blocker according to the delivery contract. Test reordered variables, repeated references, nested branches, missing translations and a source edit during review.

## Keep synchronized representations comparable

Align corresponding units by stable identity. Keep a gap for a missing unit. Link scroll by the first visible unit and local offset when line lengths differ. Allow independent inspection and a way to return to the selected pair. At narrow widths stack each pair or switch versions without losing the current unit.

Apply decisions to the reviewed revision only. Distinguish accepted, rejected and unresolved changes. Preserve an undo path where supported and check divergent edits, inserted sections and selection across a reflow.

## Produce a scoped document

Capture the selected identities or applied query at invocation. Generate from that data scope even when rows are virtualized. Include essential labels and units. Replace interactive controls with their meaningful values and omit action affordances from print.

## Translate without losing context

Identify languages by their own names. Switch locale using the current resource identity and section anchor. Preserve relevant query state, selection and drafts. Explain unavailable translations and verify a return to the original language.

## Compose a printable page

Set paper orientation and usable margins before aligning content. Reserve explicit header, footer and signature regions in the printable area. Keep related blocks together across breaks. Inspect the rendered file or print preview for clipping and repeated controls.

## Expose a share destination

Resolve the authorized destination once for all sharing controls. Present a scannable representation with a readable link alternative. Preserve contrast, margins and intrinsic proportions. Check opening as the intended recipient and surface expiry or denial.
