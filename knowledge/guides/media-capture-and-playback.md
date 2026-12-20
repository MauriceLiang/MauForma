# Record, play and edit timed media

## Capture a source

Request access after a relevant action and explain the purpose first. Distinguish unavailable, denied, busy, live and muted sources. Show the chosen source, a live signal indicator with a textual equivalent and a persistent recording indicator with elapsed time. A preview or meter alone does not imply recording. Let users stop, review, discard or save. Protect unsaved recordings during navigation with a clear choice where the platform allows. Handle source removal and release tracks on teardown. Test interrupted finalization and verify a saved result can be reopened.

## Play at the user's pace

Keep play state derived from actual media events, including buffering and rejected playback. Label transport controls by their next action. Expose current time, duration and seekable range. Preserve pause on seek and show live or unknown duration honestly. Offer captions, transcript and an alternative for visual information where needed. Make rate, mute, volume, repeat and stop choices reachable without hover. Handle a missing track, source change and background playback according to the selected policy.

## Edit a time range

Use one media clock, stable source offsets and explicit time units. Visualize the selected range independently of the playhead. Let users move each boundary via controls as well as dragging. Clamp to available media and enforce a minimum duration. Loop preview only within the chosen interval until canceled. Keep the source intact, make edits reversible and check the exported boundaries against playback.

## Synchronize sound and visual events

Derive event times from an origin, a rate and a sequence index. For generated audio schedule a short rolling window on the audio clock. Derive visual emphasis from the same timeline, skipping missed frames instead of replaying a backlog. Represent recurring accents as per-step gain or timbre, keep the mix within headroom and offer an equivalent visible cue.

Start sound on user activation. On pause, seek or rate change, cancel obsolete scheduled events and anchor the next interval to the current phase. Stop sound and release scheduled work on exit. Verify the audible and visible event together across a slow frame, mute, restart and a background interruption.

## Restore a listening position

When persistence is authorized, key a checkpoint by user, source and revision. Record confirmed playback position at intervals and on pause or exit. Restore only once metadata and the seekable range are available. Clamp stale offsets and let the user restart. A restored position does not authorize autoplay. Distinguish finished, partially played and live content. Check a different account, expired source, shorter replacement and unavailable storage.

## Adjust playback without losing context

Keep media position and elapsed wall time separate. Change rate without resetting the position, active segment or pause state. Preserve pitch for speech when supported and verify the audible result. Expose only working rates. If a requested transformation cannot be provided, describe the limitation and keep the original playable.

Clamp jumps to the seekable range and present the actual position once the seek completes. Keep mute separate from the remembered volume. Check rapid scrubbing, an unavailable rate, a source change and returning from pause.

## Display a seekable signal

Map the visible time range to the available width. For each pixel bucket keep the minimum and maximum sample so brief peaks survive resampling. Use cached peaks for long sources and invalidate them when the recording changes. Draw buffered, played and selected regions separately. Map a pointer position through the same time transform and clamp to seekable data. Provide a keyboard operable time control and readable duration. Check silence, resize and slow loading.

## Isolate a preview session

Keep preview playback and gain separate from committed media settings. Respect playback permission and offer explicit play and pause controls. Stop the old preview on item change, loss of visibility or exit. Discard late starts and release temporary resources.

## Communicate playback visually

Drive the indicator from confirmed playback on the current item. Pair animation with a static label. Stop on pause, buffering, interruption or end. Offer a stationary cue for reduced motion. Avoid suggesting measured sound levels with decorative movement.

## Control recording

Drive the meter and elapsed display from the active recording session. Exclude paused intervals. Enable resume only while the session remains usable. Stop capture before review, distinguish discard from save and release all device resources on exit.
