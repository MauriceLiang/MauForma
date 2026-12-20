# Time, scheduling and progress

## Place events on a calendar

Keep the reference zone and precision with each value. Dates without times stay civil dates. Keep unknown months, approximate years and open ends explicit. Never invent a midnight or a final day to make a partial date sortable.

Use a clear start and exclusive end for occupied intervals. Compute duration in the agreed unit. Count calendar days by date boundaries and elapsed hours by instants. Show the next date or a day offset when a range crosses midnight. For schedules expose availability in the same units across columns. Split a spanning item visually at day boundaries while keeping one identity, accessible name and edit action. Distinguish today, selected, unavailable and non-working periods with text or shape as well as tone.

## Choose a valid range

Offer a labeled text path alongside the grid. Announce the visible month and active date. Preserve the intended day where possible when switching months. Show which endpoint is being chosen, preview the intervening range and explain invalid interior days before submission. Define whether choosing an earlier end starts over or reverses the range. Expose exceptions to a repeated schedule and preview what changes after an edit.

## Track time without drift

Derive remaining time from a deadline and an appropriate clock. Recompute on visibility change, sleep and reconnect. A paused timer retains remaining duration, while an external deadline continues. Show the unit and terminal action, announce milestones sparingly and expose extensions when allowed. Avoid repeated completion events after a remount. Test zero duration, a delayed callback, clock changes and a backgrounded tab.

## Explain schedule changes

Keep the original schedule, latest estimate and observed time distinct. Compare instants in a common frame and express the signed difference in a labeled unit. Show whether the value is early, late or unchanged. A missing update must remain unknown. Explain the governing zone and date across midnight.

Prefer a confirmed terminal status over an old forecast. Keep cancellation distinct from completion or delay. Preserve the original commitment where users need to understand a change. Check a revised estimate, a stale event after completion, a day boundary and a time-zone change.

## Show age and elapsed time

Compute elapsed time from a reliable start instant and the end event or a shared clock. Define whether pauses count. Use a common refresh cadence appropriate to the displayed unit. Recompute after sleep and reconnect. Freeze finished durations. Give access to the exact timestamp with its zone. Treat missing or future origins explicitly and announce meaningful thresholds once.

## Detect overlapping reservations

Bring intervals into a common frame. For half-open intervals, a conflict requires each start to precede the other end. Apply any setup or cleanup buffer before testing. Identify the shared resource, both entries and the exact overlap. Distinguish a warning from a blocked action and preserve valid choices when proposing alternatives. Check adjacent intervals, overnight spans and changes just before saving.

## Define a reporting period

Take the first day of the week from the product's calendar policy with a locale fallback. Rotate headings and compute the first visible date from that same value. Use local date arithmetic for period boundaries. Apply the identical start and exclusive end to rows, summaries and exports. Split spanning intervals at boundaries before totaling each person's time. Check a partial period, a year change and a daylight saving transition.

## Record a moment

On activation capture the source clock immediately, before rendering or saving. Store the session, event identity, elapsed offset and optional label together. Show the new marker and acknowledge persistence separately. Preserve ordering for rapid events with equal display times. Support corrections without rewriting unrelated events. Test pause, resume, duplicate delivery and a marker at the end.

## Put relative labels in context

Pair a relative label with the localized calendar date when people act on it. Derive both from the same instant and reference zone. Distinguish calendar days from elapsed hours. Recompute on local day changes, resume and time zone changes. Check month and year boundaries and an event on each side of midnight.

## Navigate a time window

Keep one anchor date separate from the visible interval and selected range. Advance by calendar units. Clamp unavailable dates without losing the preferred day. When switching granularity keep the anchor visible, show the interval and disable moves beyond supported bounds. Test a short month and out-of-order responses.

## Estimate duration from a rate

Divide eligible work units by a stated rate. For reading estimates choose units suitable for the script and exclude noncontent. Label the rounded estimate beside the content. Update after edits and suppress estimates when inputs are invalid.

## Coordinate local schedules

Derive all local times from one reference instant and each location's zone. Show the day difference. Check local work intervals including overnight shifts, exceptions and daylight changes. Keep unknown hours distinct from unavailable time.

## Schedule repeating actions

Show the next occurrences in the selected zone. Anchor repeats to the original calendar rule. Distinguish editing one occurrence from changing the series. Derive reminders from each actual start and remove obsolete reminders when events change.

## Enforce availability

Intersect operating hours with valid local dates and remove blocked intervals. Show unavailable periods with a distinct treatment and reason. Prevent invalid selection using both pointer and keyboard. Validate again before confirmation and offer nearby eligible alternatives.

## Follow a schedule

Show milestones in a stated time order. Identify the current step and distinguish planned, estimated and observed times. Highlight an overdue transition using its expected boundary. Retain past events and reconcile late updates by event identity.

## Render time spans

Represent a continuous interval once. Clip it to visible tracks and indicate continuation at breaks. Place adjacent intervals without overlap and label an open end as ongoing. Keep the same identity and accessible description across fragments.

## Sequence timed phases

Store phase, cycle index, start and remaining duration separately. Choose the next phase from the completed cycle count. Define whether it waits for activation. On resume derive progress from the clock and do not replay missed transitions. Show the upcoming phase and its start.

## Accumulate occupied time

Intersect the requested interval with eligible spans, merge overlaps and sum durations. State how threshold crossings are interpolated. Exclude unknown time or mark the estimate incomplete. To predict a finish, consume remaining duration only within eligible periods.

## Format local date and time

Use locale-aware parts to compose the requested order, month style and precision. Resolve the zone before formatting. Include the year when ambiguous. Expose the full timestamp alongside compact or relative text and sort by the underlying value.

## Offer time increments

Generate candidate starts from the local opening boundary at the selected increment. Check the full duration against availability. State the rounding direction for off-grid input. Recalculate options on date, resource or zone changes and test the last valid slot.

## Mark the present in a calendar

Map the reference time to the same track as scheduled events. Draw a distinct current-time line when visible and mark the local day. Refresh at the displayed precision. Provide a return-to-present action that recomputes the visible period and reveals today.

## Keep timer controls in sync

Drive the remaining display and any document title indicator from one clock. Bind a pause and resume key only outside editable fields and native controls. Ignore repeated keydown events. Reconcile elapsed time on return and restore the original title on exit.
