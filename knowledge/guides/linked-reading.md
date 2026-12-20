# Follow linked content without losing the reader

Use for messages, timelines, media and linked views. [Workspace composition](product-experience-integration.md) covers region ownership.

## Coordinate views by identity

Keep one selected object or time range across list, map, chart, detail and inspector. Pass stable IDs and event origin. Avoid reciprocal update loops. On explicit selection reveal the corresponding record, scrolling just enough to make it visible once rendering settles. Do not move keyboard focus on hover. Explain filtered, missing or unavailable counterparts and preserve the way back. Use a shared textual identifier and state cue beyond color. For observed, estimated and forecast segments mark the boundary, units, uncertainty and source in the chart and accessible data view.

## Keep live updates optional

Anchor a reader who has moved away from the latest item. Insert older results without shifting their visible anchor. Show a count and direct jump to the first unread or latest entry. Follow automatically only while the reader remains at the live edge or has opted in. For long reply chains limit visual indentation while keeping the author, addressee, parent excerpt and jump to context. Keep an accessible reading order and announce meaningful updates without reading every partial token. For subscriptions expose event type, affected object, audience and ways to mute or revise them.

## Synchronize text and playback

Provide timed captions for speech and meaningful non-speech sounds, speakers and an accessible transcript. Link segments to the media clock, seek on explicit activation, highlight the active segment and expose duration and current time in words. Let readers pause following without stopping playback and resume following explicitly. Preserve manual focus and reduced motion preferences. Provide a play or pause control and a useful static alternative when media fails.

Test seeking near boundaries, delayed loading, incoming content during manual reading, empty links, keyboard activation and returning from detail.

## Control timed sequences

Keep an explicit current item, total when known, play state, elapsed time and next destination. Make wrapping, stopping and replay deliberate choices. Provide previous, next, pause and direct selection with names and keyboard access. Pause automatic advancement during interaction, on focus or when hidden. Respect reduced motion and a user's explicit pause. Changing items must not steal focus or announce every automatic transition. Recover from a missing item without an endless retry loop.

## Navigate long content

Provide a heading outline with meaningful destinations. Keep fragment links shareable, account for sticky headers when revealing a target and preserve a route back from footnotes or references. Mark the current location without forcing focus on scroll. When entries are virtualized, locate the target by identity, load the surrounding window, then restore focus to the rendered item. Offer a stable reading path when scrolling or highlighting is unavailable.

## Reveal context on demand

Treat auxiliary information as a view preference over intact source records. Give the disclosure a precise scope and expose whether it is active. Preserve semantic associations and any essential accessible names when hiding a visible label. Keep the active passage, selection and playback position stable as the layout changes.

For a global visibility change, anchor the currently read item across reflow. If a hidden item held focus, return focus to its controlling element. Check a long passage, an active highlight and repeated toggling.

## Present one item at a time

Give the active item a viewport-sized region after accounting for controls and safe areas. Contain essential image content. Keep long descriptions reachable even at large text sizes. Show position and total where known, with labeled previous and next actions and a way back to the overview. Preserve the current identity after resizing. Support deliberate swiping without trapping ordinary scrolling or relying on gestures alone.

## Resume at a meaningful location

Persist an address within the work, such as a stable section and offset, with the revision and reader scope. Restore after layout settles. Resolve a removed location to the nearest surviving section and explain the change. Keep explicit links and deliberate user navigation ahead of automatic restoration. Offer a way to start over. Check changed font size, late media and returning on a different width.

## Navigate a long document

Build links from stable section anchors in document order. Offset jumps for sticky content. Mark the current section from visible boundaries, including the short final section. Keep the active entry visible without stealing focus or growing history on passive scroll.

## Mark passages for later

Anchor each mark to the source identity, revision and text or time range. List marks in reading order with context. Make previous and next actions reveal the relevant passage and preserve a return point. Identify stale marks when the source changes.

## Adapt a paged reader

Define page order from the reading direction. Keep standalone pages outside pairing. Fit a spread only when both pages remain legible. Preserve the active page across resize, rotation and fullscreen transitions. Keep an exit control available.

## Act on a selection

Capture the selected range and document revision before opening actions. For a derived record, seed editable content from the selection and retain a source link. Preserve surrounding text and restore the range on cancellation.

## Control a sequence

Expose previous and next controls with keyboard equivalents. Define what happens at either end. Require an explicit start when progression is manual. Preserve the current item after interruption and announce the new position without moving unrelated focus.

## Adapt reading preferences

Expose size, leading and background choices near the reading controls. Apply them to the content without scaling the surrounding toolbar. Retain the reader's anchor during reflow. Respect the chosen scope, support reset and keep controls readable on the new background.

## Keep active content in view

Associate the current position with a stable item. Bring it to the requested alignment inside the scrollable area, accounting for persistent controls. Suspend automatic movement during user scrolling, selection or editing. Offer a direct return to the current position.

## Present media without distractions

Apply the requested solid backdrop to the full viewing area including letterboxing. Keep controls distinct from both backdrop and media. Preserve zoom, item and focus on entry and exit. Support swipe alongside visible navigation without trapping scroll or zoom.

## Enter a focused view

Expand the active workspace in response to a deliberate action. Hide nonessential controls and internal metadata without destroying their state. Offer an accessible exit and a fallback if fullscreen is unavailable. On exit restore the prior geometry, scroll and focus.
