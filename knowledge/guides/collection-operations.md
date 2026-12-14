# Working safely with many records

Use this for finding, selecting, importing and changing collections. See [comparison](comparison-page-design.md) for comparable measures and [run monitoring](task-center-run-monitor-design.md) for long operations.

## Find and retain a working set

Distinguish empty collections, no matches, loading, stale results and failed refreshes. Keep active filters visible with individual removal and reset. Tie sort order to a stable secondary key. Ignore out-of-order search responses. Distinguish row identity from its current position and retain selection by durable ID across pagination and sorting. Announce counts when filtering hides selected items. Restore the originating row and visible context on return, with a nearby fallback if it no longer exists.

When supported, encode shareable query, sort, page and filter values in a versioned URL using stable field names. Exclude secrets and private drafts. Validate restored values, permissions and missing records on entry. Preserve history through apply, back, forward and refresh. Validate with another authorized viewer.

## Preview bulk changes

Make current page, explicit selection and all matching results distinct. Show the affected count, excluded items, exceptions and destructive consequences. Check that a changing filter or refreshed page cannot silently change the commit scope.

For imports, preview representative rows, map source columns to typed fields, flag missing headers and show how duplicates are identified. Count new, updated, conflicting, skipped and invalid records before writing. For merges show the surviving identity, field precedence, related objects and attachment conflicts. Require a decision on unresolved conflicts. Keep invalid rows editable or exportable with row identifiers and reasons.

## Execute and reconcile

Revalidate the preview if source data changed. Make per-record state visible during processing. Keep successful outcomes and retry only failures when the service supports that scope. For an unknown outcome, reconcile before replay. Offer cancellation and reversal only where the service implements them. Check zero rows, boundary pages, mixed eligibility, changed data and partial failure with a representative dataset.

## Match names and identifiers predictably

Preserve the original display text. Keep exact identifiers distinct from human-readable aliases. Apply the same documented case folding, locale, accent and alternate-script rules in suggestions, search and highlighting. Generate initials or transliterations from trusted aliases where available. Resolve ambiguous matches with secondary context. Keep incomplete composition out of remote requests. Preserve the typed query on failure and provide a clear way to broaden a zero-result search.

## Turn repeated input into explicit changes

Define whether another occurrence means increasing a quantity, selecting an existing item, replacing a value or rejecting a duplicate. Separate a distinct user action from a bounced event or retried request with the same operation ID. For rapid capture show the last recognized item, updated quantity and cumulative total together. Allow direct correction or reversal, provide an equivalent manual entry path and surface unrecognized input without disturbing accepted records. Test consecutive identical values, reordered acknowledgements and a slow response after cancellation.
