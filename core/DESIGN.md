# From a product fact to a working screen

Use this for a substantial design decision. Keep the reasoning in the current work unless it will help the next change. A local fix can use the relevant row directly.

## Find the decision

Finish this sentence in the user's terms. “Someone arrives with ___, needs to ___, and can tell it worked because ___.” Inspect one real record, passage, image or event. Identify the fact that changes what the person does next. Put that fact and the action it informs within the same reading path.

Use the existing product, brief and content before asking questions. A missing price, permission or data source can change the product promise. Ask when no authorized choice resolves it. A reversible styling choice within delegation can be made now.

| Dominant task | Let this lead | What earns space beside it | What survives a narrow viewport |
| --- | --- | --- | --- |
| Operate | Current object, status and next action | Controls used together, comparison baselines and consequences | Selection, scope and a way to finish |
| Read | A passage, finding or question | Evidence, source, date and qualifications | Reading order, anchors and return position |
| Persuade | Specific benefit with credible proof | Terms, cost, alternatives and next step | The offer and material constraints before commitment |
| Experience | The subject at an intentional scale | Orientation and control over time or viewpoint | A meaningful still, navigation and a direct content path |

Modes describe a person's activity. A catalog might open with an immersive exhibition and switch to dense comparison. Carry the chosen item between them.

## Make a compositional choice

Sketch competing arrangements mentally using the same actual content. Change what occupies space or how the user acts. Select by the cost of the frequent task, clarity of the first screen and behavior under pressure. Implement the winner. Present variants only when requested or when the user owns a consequential unresolved choice.

**Worked example — deciding which shipment needs intervention.** A timeline reveals the order of events for a single shipment. A list sorted by the last safe action time lets a dispatcher compare deadlines across many shipments. For a dispatcher, lead with that list. Align times, show the specific delay beside the affected stop and put the timeline inside the selected shipment. On a phone, make details a destination and restore the same row on return. If the person is the recipient tracking one delivery, the timeline earns the main column.

Keep one continuous surface for items scanned together. Use a boundary when the enclosed object can be moved, selected, understood or acted on independently. Try removing the boundary first. If ownership disappears, restore the lightest cue that explains it. See [composition](../knowledge/guides/layout-archetype-selection.md) and [content priority](../knowledge/guides/page-density-and-content-priority.md).

## Allocate space by task

Walk the real content in reading order. Group what people scan, edit or submit together. Identify which object benefits from the next 300 px of width. A timeline may reveal more events, a table another useful column. When extra width only separates a value from its action, bound that group and leave the surplus outside the task.

For each proposed split, name the comparison or simultaneous work it enables. Try the longest item beside the shortest, an odd count before a full-width section and one expanded item. Compare with a continuous flow at the same width. If the split repeatedly interrupts reading or pushes the next task down, regroup by purpose. Preserve meaningful empty space, independent galleries and deliberate asymmetric layouts. Avoid filler cards, forced heights and visual reordering that breaks keyboard order.

## Give the product a visual identity

Pick a characteristic of the actual subject. Translate it into layout, type and one recognizable detail. Imagine removing the logo. Which decisions still identify this product?

- **Field recordings.** Let the recorded duration control the waveform width and time scale. Set timestamps in aligned numerals. Carry the playhead color into the active transcript line. If audio fails, keep transcript anchors useful.
- **Ceramics archive.** Preserve the silhouette and relative scale of each object against a consistent ground. Let short accession labels establish the rhythm. Use a glaze color from the selected piece sparingly, with independent readable text colors.
- **Billing reconciliation.** Build the page around a shared decimal axis. Put discrepancies in the first scan path and distinguish disputed amounts with words as well as color. A restrained interface can have a strong identity.

Transfer the reasoning to the current subject. Avoid importing the examples' layouts. When no appropriate imagery exists, use typography, real data or an original diagram to carry the composition. Keep rights, aspect ratios, crop and loading behavior explicit.

| Decision | Concrete move | Failure signal |
| --- | --- | --- |
| Type | Compare the longest real heading, dense paragraph and numbers in the target script. Tune measure, weight and line height independently. | A translated label breaks a control or every line competes with the heading. |
| Color | Assign semantic roles to ink, surface, action, selection and status. Rebalance luminance for each theme. | Muting the accent makes the task impossible to understand. |
| Rhythm | Group by shared alignment and closer internal gaps. Reserve larger breaks for changes in subject. | Removing panel fills destroys every relationship. |
| Material | Give depth to surfaces that actually move above other content. Choose opaque fallback first. | Shadows or blur obscure state or make text depend on the backdrop. |
| Motion | Connect a change to its origin. Preserve the live position and velocity on retargeting. | A reversal jumps, repeats an entrance or loses keyboard focus. |

For detailed decisions use [typography](../knowledge/guides/typography-hierarchy.md), [palette](../knowledge/guides/palette-art-direction.md), [icon direction](../knowledge/guides/icon-art-direction-gate.md) or [creative scenes](../knowledge/guides/creative-scene-selection.md) as needed.

## Build the first complete interaction

Trace one real input through its owner, request, rendered outcome and return path. Decide what survives each interruption.

| State | Typical owner | Recovery question |
| --- | --- | --- |
| Shareable search, filters, object | Route or URL, excluding sensitive values | Does Back return to the same result? |
| Committed change | Existing authoritative store or service | Can an ambiguous request be reconciled before replay? |
| Unsaved draft | Editor or existing authorized persistence | What happens on validation failure or navigation? |
| Temporary overlay | Trigger and focus manager | Where does focus go if the trigger disappears? |

Use actual contracts. Represent stale, absent, zero and failed data distinctly. For asynchronous results, prevent late responses from replacing newer choices. For writes, preserve input and use the service's supported recovery semantics. Avoid retrying an ambiguous mutation blindly. If an integration is unavailable, expose its real limitation and finish independent paths.

Implement the shared primitive where its behavior is owned. Bind it to the real route, adapt to narrow widths and keyboard access, then reuse it. Save the change before optional enhancements.

## Keep decisions useful

Prefer the project's existing design record. Save only reusable choices with their rationale, scope, source owner and reconsideration trigger. For example, “The scan list sorts by last safe action time because dispatchers act across routes. Revisit if the service removes that timestamp.” Separate inherited behavior from user approval. Reconcile stale notes with current instructions and code. Keep private data and temporary progress out of the shared design record.
