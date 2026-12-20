# Keep work recoverable across interruption

Use for drafts, transfers, offline changes, concurrent edits and restoration. [Run monitoring](task-center-run-monitor-design.md) covers the visible lifecycle of a background operation.

## Separate local, pending and confirmed state

Identify each record, owner and revision. Distinguish unsaved edits, a durable local draft, queued changes, sending, accepted changes, rejection, conflict and unknown delivery. Show where work is saved and how recent it is. Only report remote success after confirmation. If offline retention is allowed, persist the minimum draft and pending operations in user-scoped storage. Handle quota, expiry, account changes and unavailable storage. On shared devices offer a clear opt-out where supported and remove stale resume hints when disabled. Avoid storing sensitive fields or copying them into URLs.

## Resume safely

Restore the correct document, section, scroll anchor, active control and caret or selection after content is ready. Use stable record and text offsets with a nearby fallback if content changed. Do not move focus after the user starts new work. Keep focus visible and recheck text composition. Resume media only by user choice.

For resumable transfers, bind the session to the original file identity. Query acknowledged ranges, send only missing parts and verify final completion. An expired session, different file or absent server support requires a clearly described restart. A local progress counter alone cannot establish a remote offset.

## Reconcile differences

On reconnect, replay only pending operations with their original identity and base revision, respecting dependencies. Query unresolved results before retry. Stop on conflicting updates. Show original, local and current versions, preserve both sides and let the user choose or merge where permitted. Distinguish discarded changes from a failed sync. For version history preview differences before restoring into a new revision and preserve the prior record.

Verify interruption before and after acknowledgement, reopening, stale tabs, two writers, constrained storage, retry, cancellation and sign-out. Inspect actual persisted state after reload.

## End a shared session cleanly

Separate the lifetime of the device from the user's session. After a completed task, provide an accessible confirmation and time to collect the result. Offer an explicit finish control. For inactivity, warn before expiry and allow an extension when policy permits. On handoff or expiry cancel pending UI work, clear user-scoped state and return to a neutral start. Prevent late responses, history and restored tabs from revealing the previous user's data. Test the next person starting immediately and returning via Back.

## Make undo and concurrent edits understandable

Identify the last reversible action and the affected objects. Group one gesture or bulk command as a single change where possible. Keep undo available beyond a transient notification through a persistent history when supported. Distinguish a local inverse from a remote compensating action. Revalidate an inverse against intervening edits and report partial failure. Show presence and ownership separately from hard locks. Provide a way to recover from an abandoned lock without silently overwriting another editor.

## Guard unfinished changes

Compare the draft with the last acknowledged revision. Guard navigation only while meaningful edits remain. Offer stay, discard or an available save path. Resume the intended destination once after a successful choice. Retain recovery data when exit prompts are unavailable.

## Keep personal annotations private

Attach a note to the intended record and author. Show its audience before submission. Use the authorized visibility scope for reads and writes. Preserve the draft across a failed save and separate editing one's own note from moderation.
