# Accessible choices and transient surfaces

## Choose and search options

Prefer native controls for simple lists. Keep the typed query, active option and committed selection distinct. Provide type-ahead for long lists. Match the displayed label and supported aliases. Show languages by their own names with the appropriate language and direction, adding a second label where useful. Announce result count, empty and loading states. Keep the active option in view, commit intentionally and let Escape discard exploration. For token lists provide named removal actions and preserve text entry on deletion.

## Open and dismiss layers

Use a disclosure for content, a menu for commands and a modal only for a genuinely blocking decision. Provide keyboard and touch access to hover content. Let the pointer reach an interactive layer without crossing a dismissal gap. Place it within the visible viewport and reposition after resize or scrolling. For a modal, contain focus, suspend background interaction and keep an explicit exit. Close the deepest layer first. Restore the previous scroll owner and focus the trigger or a nearby surviving control. Test nested layers and a removed trigger.

## Move among related controls

Expose the role, accessible name and controlled region. Use one tab stop for a composite with a clear internal movement model. Use manual activation when loading a panel is slow. Preserve a valid focused item when collapsing its parent. Keep open branches by stable ID across refresh when requested, pruning removed or inaccessible branches. For hierarchical checks show partial state and define whether selection includes unloaded descendants. Verify keyboard, touch and screen reader behavior after filtering.

## Switch a view or capability

Use a checkbox for inclusion in a later submission, a switch for an immediate binary preference and a radio group for one choice among mutually exclusive modes. Keep the accessible name stable while the checked state changes. Make the label operable and pair the active state with a cue beyond color. Explain dependencies beside a disabled control.

When toggling visibility, derive the control and its target from the same value. Preserve the underlying data and unrelated playback, selection or scroll state. Restore focus before hiding a focused descendant. Check keyboard activation, reversal and a rejected save.

## Work within a selection limit

Define scope and eligibility before counting. Derive selected, available and remaining counts from a set of stable identities. At the upper bound keep selected items removable and prevent additional choices through every input path. Explain the limit at the attempted action. At a minimum boundary distinguish incomplete progress from invalid submission.

For a group command show its mixed state. If the entire group cannot fit, ask for a smaller explicit set unless a predictable partial rule is already agreed. Reconcile disabled, hidden or removed items and revalidate at commit.

## Navigate options without accidental commitment

Separate the textbox draft from the active suggestion and committed value. Arrow keys explore available choices. Keep the highlighted option mounted and visible. Announce changes through the control's supported accessibility pattern. Commit only an identified choice or a valid custom value under the field's policy. Do not submit the containing form when confirming a suggestion. Escape closes the list and restores the prior value where appropriate. Test empty results, composition, blur during pointer selection and delayed responses.

## Reveal details in place

Use a named disclosure button next to the summary. Keep navigation and expansion separate. Bind the expanded state and controlled region to the record identity. Reveal only that item's details directly after its summary. Let keyboard activation and pointer activation share the same action. Restore focus before collapsing focused content. Preserve the reader's scroll anchor through loading and filtering.

## Choose a variant

Model a mutually exclusive choice as a named group. Pair each visual sample with an accessible value. Distinguish selected, focused and unavailable states with more than color. Resolve combinations to a stable variant identity. Update image, price, stock and action from the same choice. Ignore late responses for prior variants. Explain invalid combinations and preserve choices that remain valid.

## Use a temporary alternate view

Keep the normal state intact while an alternate view is held. Track the initiating key or pointer. Ignore auto-repeat and avoid intercepting typing or native activation. End the temporary state on release, cancellation, lost capture, window blur and unmount. Offer a visible toggle for anyone who cannot sustain a press. Verify the original position, selection and focus after each exit.

## Layer dismissible controls

Route dismissal to the highest active layer that owns the interaction. Consume a handled Escape once. Include portaled descendants in the parent's inside region. Avoid passing the opening or closing pointer event through to the layer below. Restore focus to the live trigger or a logical fallback and keep parent drafts intact.

## Make actions independent inside a row

Provide a real link for navigation and sibling controls for secondary actions. Exclude interactive descendants, text selection and drag completion from background activation. Avoid nested interactive elements. Check that pointer, keyboard and touch each trigger only the intended action while modified clicks retain normal link behavior.

## Separate draft and applied choices

Keep pending choices separate from the last applied set. Preview scope locally. Commit the complete set once on Apply and reset invalid cursors. Cancel restores the applied set. Name which values Reset clears. Keep pending edits available after a failed commit.

## Keep shared controls consistent

Put a shared preference at the narrowest common owner. Bind every participating control to its stable value and update dependents in one change. Keep independent expansion and focus keyed locally. Define behavior when a panel lacks the chosen option or mounts late.

## Edit one choice without losing others

Change only the targeted dimension. Preserve other choices while valid. Recompute eligible combinations, affected labels and dependent actions together. If a prior value becomes invalid, explain what changed and request a replacement before committing.

## Control visibility by state

Set initial disclosure from relevant state at first load. Treat later user choices as explicit overrides per item. Keep the trigger state synchronized with visible content. Move focus out of hidden descendants and preserve unaffected work.

## Navigate a modal task

Give the surface a visible name and move focus to an appropriate starting point. In a modal keep the background inert and the tab sequence inside. Offer a visible close action and well-defined Escape behavior. Restore focus to the invoking control on exit.

## Switch peer panels

Associate each tab with its own panel. Keep one tab in the tab order and move between peers with direction keys. Use manual activation when switching is slow. Preserve per-panel work and prevent focus entering hidden content.

## Reveal more information in place

Use a named button with expanded state and a controlled region. Choose whether opening one section closes another. Keep collapsed content out of sequential navigation. Preserve the trigger's position and focus through layout changes.

## Place and label an action

Use the requested label verbatim for visible and accessible action text. Otherwise choose a verb and object that describe the actual effect. Place the action by its target. Show it only to eligible users and preserve keyboard order when its position changes.

## Open secondary detail

Use an anchored preview for brief information and a side panel when users need to inspect details beside the list. Retain filters, scroll, selection and unsaved input. Close without navigating away. Keep focus inside modal variants and restore the trigger on dismissal.

## Make icon actions discoverable

Choose a symbol recognizable for the actual operation. Give it a concise accessible name. For unfamiliar actions add visible text. Provide hover and focus labels without blocking adjacent controls and a touch alternative. Verify the whole hit area.

## Repeat a held action

Activate once before repeating. Start repeat after a deliberate delay and enforce the same bounds on every step. Stop on release, cancel, blur, lost capture or removal. Avoid a second click after release. Keep a single-step keyboard control available.

## Preserve contextual selection

Derive the visible summary and selected state of each control from one identity set. List selections in the requested order. Allow removal from either representation. Keep valid selections across view changes and reconcile unavailable values explicitly.

## Change the state of one item

Bind the action menu to the specific item and name its effect. Keep frequent operations visible and group secondary actions. Apply the requested position or state to the stable identity. If it moves, keep a logical focus target and announce the result.

## Connect a trigger to its destination

Bind the trigger to the existing destination with the active item's identity. Use a link for a location or a button for an inline surface. Avoid duplicate layers on repeated activation. On closing restore the prior context and focus to a live trigger.

## Resolve keyboard commands in context

Route keys to the innermost active interaction. On Escape cancel the current selection, edit or popup without triggering parent actions. Reserve arrows and Enter for native editing when input has content or composition is active. Provide visible alternatives.

## Offer spatial action alternatives

Keep both faces attached to the same item. Use an explicit action to reveal the other face. Map each swipe direction to a visible equivalent control. Commit only past the intended threshold. Allow reversal and avoid fighting vertical scrolling.

## Choose between presets and custom values

Bind a preset and its explicit equivalent to one normalized value. Indicate the active choice and update dependent results together. Resolve moving time windows at activation. Preserve unrelated input when switching modes.
