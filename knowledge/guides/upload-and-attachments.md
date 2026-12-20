# Select, validate and transfer files

## Choose and inspect files

Provide an ordinary labeled file input alongside optional drag or paste. State count, size and format limits before selection. Preserve valid files when others fail, show each rejected item's reason and make removal keyboard accessible. Use stable local identities independent of filenames. Handle duplicate names explicitly and retain the intended order through asynchronous preview generation. Revoke temporary preview URLs after use. Treat client checks as early feedback and show authoritative validation failures.

## Manage the transfer queue

Separate queued, transferring, remote processing, ready, failed and canceled states. Limit parallel work to a supported level. Distinguish counted bytes from completed files. Retry only unresolved transfers and verify resumable offsets with the service. Keep cancellation local to the intended item and ignore late progress after removal. Warn about unsent work before abandoning a queue. Verify a mixed batch, offline transition and a rejected finalization.

## Use an existing attachment

Expose a meaningful name, version, type and size alongside an accessible preview or download. Distinguish detaching a reference from deleting a shared source. Preview a replacement before committing and retain the working version until the new one is accepted. Check stale links, missing permission, concurrent replacement and rollback after failure.

## Derive the featured item from order

When order determines prominence, derive the featured item from the first eligible entry in the current sequence. Show which item is primary and how moving or removing items changes it. Preserve order independently of upload completion. Reconcile rejected moves and an empty sequence.

## Check required evidence

List required evidence before file selection and mark each requirement as missing, pending, accepted or rejected. Derive format-specific metadata such as dimensions, duration or page count from the actual file. Explain unavailable values. Recheck after replacement and removal.

## Choose an identity image

Keep the stored image separate from its display preference. Allow a fallback such as initials without destroying the original. Derive initials using the display language and retain an accessible name. Update all visible references after a successful change.
