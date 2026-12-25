# From first keystroke to confirmed change

Use this for input, validation and transaction behavior. [Form layout](settings-form-layout-gate.md) determines which fields save together. Respect the product's actual validation, authorization and transaction contracts.

## Preserve incomplete input

Keep the editable string separate from its parsed value. Accept intermediate values while typing. Wait for composition to finish before transforming text or interpreting Enter. Offer format help up front. Report a malformed completed value on blur or submission, then clear the error as it is corrected. Associate specific text with each invalid field. On failed submission summarize errors, link to the affected fields and preserve all valid edits.

For pasted lists, use the supported delimiters and quoted field grammar. Keep one editable item per value and mark invalid or repeated items individually. Preserve raw input for correction. For numbers, use the chosen locale, currency, unit and precision. Reject ambiguous grouping or decimal separators with a worked example. Keep rounding consistent with the service.

## Preview, authorize and submit

Distinguish the actor from the account, subject and recipient. Show only eligible choices. When acting on another person's behalf, display whose record will change and revalidate authorization before committing. Hide unrelated private data. Make optional details skippable where permitted. Separate delivery preferences from required acknowledgements. For generated messages, show the actual recipient-facing output with substitutions and a plain fallback. Preview must have no delivery side effects.

Keep the review step editable and retain context when the user returns. Prevent repeated activation during a pending mutation. Reconcile a timeout with the authoritative result before retrying. For consequential changes, show the object, scope and permanence at confirmation and provide a real undo only if supported.

## Reconcile a repeated or uncertain action

When an action seems unresponsive and the user reports two charges, orders or messages, investigate the committed outcome first. Use existing records or a safe test double. Never replay a real purchase to reproduce a duplicate.

Trace click, keyboard submission and retry to the same mutation owner. Acquire the pending guard synchronously before the first await. Show immediate progress and keep the user's draft. A disabled button alone cannot prevent a second request after reload. Reuse the service's existing idempotency contract for one intent. A new purchase needs a new identity.

On timeout or interrupted navigation, show the outcome as unknown. Check the authoritative status using the existing reference before offering a retry. If lookup or safe deduplication is unavailable, expose the uncertainty and a recovery path. Never promise exactly-once delivery from a client lock. Verify rapid activation, slow response, lost acknowledgement, reload and rejection. Assert the committed count as well as the visible receipt.

## Confirm, amend and revoke

Present the confirmed result, service reference, effective time with timezone and any pending steps. If changes remain permitted, open an amendment from the saved version, show differences and confirm the revised result. Explain locks or expired eligibility. Give preferences a persistent route back after a prompt disappears. Support withdrawal where available and show when it takes effect. Test cancellation, validation, double activation, server rejection, reload and reopening with changed authorization.

## Branch without submitting stale values

Derive visible fields, eligibility and the submission payload from the same conditions. When a controlling answer changes, omit inapplicable values from validation, totals, review and submission. Preserve a private in-session draft for a reversible branch only when allowed. Explain before dropping substantial edits. Recalculate dependent choices and tell the user which selections became invalid. Test changing the parent twice, navigating backward and reopening an older submission.

## Handle changing availability

For shared capacity show when an option was checked and whether a hold exists. Recheck on commit. Explain expiry, concurrent claims or changed terms next to the choice and preserve the rest of the form. Offer the next available option, notification or queue only when supported. Separate joining a queue from a confirmed allocation. Show how to leave and what happens if an offer expires.

## Make time and identity explicit

Distinguish an all-day local date from an instant and from a recurring wall-clock time. State the governing zone when users or venues differ. Confirm ambiguous times at a clock change. Preview local conversion and show whether an edit affects one occurrence or a series. For a handoff to an external calendar preserve the event identity, revision, duration and zone. Expose a recovery path if the handoff is unavailable. Opening the target alone says nothing about delivery.

## Gate actions by consequence

Evaluate the actual change against the prior committed state. Allow low-cost reversible edits directly when authorized. For changes requiring confirmation show the affected people or objects and the specific consequence before applying anything. Recheck eligibility at commit. Cancel restores the prior state and focus. Verify both branches and a change that becomes invalid while awaiting consent.

## Track a position in a queue

Distinguish available, full, queued and admitted states. Offer enrollment once when eligible. Show confirmed position or an explicit unknown state, with the last refresh time. Provide a scoped withdrawal action where supported. Preserve the last confirmed state on failure. Reconcile simultaneous promotion and withdrawal before offering another action.
