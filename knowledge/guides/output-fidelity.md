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
