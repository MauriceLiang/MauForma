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
