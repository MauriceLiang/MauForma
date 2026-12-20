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

## Define a search boundary

Specify the searchable fields and whether related objects participate. Apply access rules to both matches and previews. Group child matches under the correct parent, identify the matching field and reveal the relevant child when opening a result. Count the same unit the user sees.

Give submission one handler for the form and keyboard. While composing text, let the input method consume confirmation. When suggestions are active, distinguish accepting a suggestion from running the query. For zero matches show which constraints can be relaxed. Suggest a change with a predicted count only when backed by actual results.

## Derive progress and follow-up sets

Store per-item status by identity. Derive group membership, counts and completion from the same snapshot used for the visible items. Give each toggle a distinct name. When a record changes groups, update both totals together. Separate visible counts from collection-wide counts, especially on partial pages.

Build a follow-up set using an explicit predicate on a chosen revision. Explain whether later changes update the set or apply to a new session. Keep prior outcomes intact and handle an empty set, removed records, repeated activation and changes arriving during review.

## Combine constraints without losing context

Define whether alternatives inside one facet are combined by union or intersection. Apply different facets together. Make inclusive endpoints, missing values and option counts explicit. Derive displayed results and counts from the same permissions and filter snapshot. Separate staged choices from applied constraints when confirmation is needed.

Show the active constraints near the results even when the picker closes. Allow individual removal and reset. On a narrower set, return to a valid page and retain the initiating control. Check incompatible choices, an empty result, back navigation and a restored value that is no longer available.

## Keep priority ordering predictable

Define ordered priority groups separately from the direction of a numeric, date or text key. Put missing values in a deliberate group and break ties by a durable identifier. Apply the same order before pagination. Expose the current direction and precedence, let people restore the default and avoid moving a focused record mid-action.

## Offer shortcuts to a subset

Express a shortcut as named constraints over the same working set as manual filtering. Use the active identity for personal views. Define whether applying it replaces or intersects existing filters. Show the active choice, its scope and a way back. Test a role change, zero matches, refreshed data and manually changing a preset.

## Transfer members between groups

Record the item, both group identities and the intended insertion point. Check target eligibility before committing. Update membership once and derive counts, durations and subtotals for both sides from that same revision. Retain the original position for rollback. Check empty groups, stale targets and a move within one group.

## Synchronize views of one record

Bind list, detail and preview to the same record key. Apply accepted changes to the shared representation and recompute affected badges, order and filters. Keep unrelated drafts isolated. If the active record disappears, explain the change and return focus to a stable nearby location. Ignore obsolete responses after switching records.

## Exchange assignments

Validate both destinations with the two original assignments released together. Preview the proposed pair. Commit both changes atomically or restore both originals. Keep history and dependent totals attached to the correct identities.

## Keep a history per item

Record transitions against the stable item with actor and effective time. Show the most recent qualifying entry beside the item. For prior state exclude the current entry. Break equal timestamps consistently. Distinguish no history from unavailable history.

## Evaluate relational constraints

Compare normalized values within the relevant group or adjacent periods. Recompute on changes to either side. List violations with the affected item, reason and a direct path to correction. Distinguish advisory warnings from blocking constraints.

## Select across pages

Key selection by record. Expose page selection separately from all matching records. Bind the latter to the applied filter and track exclusions. Show scope and count before a batch action. Reconcile failures individually.

## Organize a hierarchy

Represent ancestry by stable parent keys. Show the current path and separate expansion from selection. Reject cycles before moving a branch. Recompute affected ancestor totals and retain expansion for unchanged nodes.

## Keep linked fields together

Resolve related fields from the active record and its linked identities. Display them under explicit labels near the decision they inform. Preserve relevant context when opening the detail and clear the previous record's fields before resolving another.

## Derive a visible subset

Apply eligibility and visibility rules before rendering, counting or ranking. Omit empty placeholders when gaps carry no meaning. Preserve meaningful missing intervals on a time axis. Keep excluded records intact and explain a completely empty set.

## Recover archived records

Separate reversible archive from permanent deletion. Keep archived items discoverable in a distinct view. Restore by identity and prior location after checking current permissions, parent existence and name collisions. Refresh both views on success.

## Update a shared entity

Bind references to a shared entity key. For a global edit preview affected references and update the canonical field once. Preserve independent overrides. For a local replacement detach or override only the selected occurrence. Verify both the edited view and another reference.

## Make recommendations explainable

Filter out unavailable or disallowed candidates first. Rank the remaining options using the stated preferences and explain the strongest match. Use a stable tie break. Provide alternatives or a clear fallback when preferences are missing or no candidate qualifies.

## Sample from a constrained set

Build eligible groups before sampling. Draw without replacement where required and remove a group from consideration when its quota is met. Validate requested size against actual capacity. Keep the drawn set stable through rerenders and expose a deliberate redraw.

## Organize user defined labels

Give each label an identity independent of its name and color. Check duplicates on creation. Distinguish detaching one assignment from deleting a label everywhere. Update filter choices, matching rows and counts after a change.

## Order a constrained list

Partition special records first. Apply the requested leading or trailing group, direction and secondary comparison. Use stable identity to break remaining ties. Sort across the working set before pagination and preserve active selection.

## Locate a subset quickly

Provide a labeled control appropriate to the value set. Derive options from the authorized scope, using calendar boundaries for periods. Show active criteria and the resulting count together. Clear only the requested constraints and retain unrelated search terms.

## Synchronize multiple selections

Keep selected identities through a bulk edit, including partially failed records. Update selected counts and the mixed master state after each change. Distinguish clearing selection from clearing a filter. Make the current operation's scope explicit.

## Control the next item

Keep the current item separate from pending items. For shuffle permute only eligible pending identities once. Retain the original sequence for restoring order. Apply insertions, moves and removals by identity and show which item comes next.

## Act across a filtered scope

Derive every scope count from the same data revision and name the active subset. Reveal the action bar when selection becomes nonempty. Show how many records will change. Offer clear selection with a keyboard path and preserve unrelated filters.

## Manage collections

Create a named group with its own identity. Support inline rename with validation, cancel and an alternative to double click. Move selected members in one operation and update both counts. Explain where members go when their group is removed.
