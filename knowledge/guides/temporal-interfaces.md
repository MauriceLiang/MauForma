# Time, scheduling and progress

## Place events on a calendar

Keep the reference zone and precision with each value. Dates without times stay civil dates. Keep unknown months, approximate years and open ends explicit. Never invent a midnight or a final day to make a partial date sortable.

Use a clear start and exclusive end for occupied intervals. Compute duration in the agreed unit. Count calendar days by date boundaries and elapsed hours by instants. Show the next date or a day offset when a range crosses midnight. For schedules expose availability in the same units across columns. Split a spanning item visually at day boundaries while keeping one identity, accessible name and edit action. Distinguish today, selected, unavailable and non-working periods with text or shape as well as tone.

## Choose a valid range

Offer a labeled text path alongside the grid. Announce the visible month and active date. Preserve the intended day where possible when switching months. Show which endpoint is being chosen, preview the intervening range and explain invalid interior days before submission. Define whether choosing an earlier end starts over or reverses the range. Expose exceptions to a repeated schedule and preview what changes after an edit.

## Track time without drift

Derive remaining time from a deadline and an appropriate clock. Recompute on visibility change, sleep and reconnect. A paused timer retains remaining duration, while an external deadline continues. Show the unit and terminal action, announce milestones sparingly and expose extensions when allowed. Avoid repeated completion events after a remount. Test zero duration, a delayed callback, clock changes and a backgrounded tab.
