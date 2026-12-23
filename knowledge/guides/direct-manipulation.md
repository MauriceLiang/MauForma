# Accessible direct manipulation

Use for dragging, reordering, drawing, resizing and continuous values. Prefer the project's existing accessible controls. Preserve normal scrolling and zoom outside the active interaction.

## Offer equivalent actions

Start with a labeled native control where feasible. Expose name, role, current value, bounds and units. For custom scales provide meaningful spoken values such as elapsed time or a named step. Keep visible and spoken values derived from the same state. Provide precise keyboard increments, endpoint shortcuts and a direct numeric or menu alternative. Preserve visible focus and usable targets at zoom. Allow a reachable alternative placement for frequently used tools when the workspace permits.

## Handle pointer and keyboard input

Track the active pointer and capture it for the gesture. Reject incidental touches while a pen stroke owns the canvas where device signals allow it. Apply a movement threshold before starting a drag. Constrain movement to valid bounds. For angular controls unwrap angle across the origin and supply an equivalent linear control. For split views or comparison wipes keep both sides aligned and offer discrete positions.

During reordering, show the intended insertion point. Scroll the owning container near its edges using bounded speed, recompute targets after scroll and stop on drop, cancellation or lost capture. Offer move before, move after or move to destination without dragging. Keep focus on the moved item and announce the result. Escape or interruption should cancel uncommitted changes.

## Keep the thumb under the pointer

For a lagging slider prefer a native range. For custom controls preserve the grab offset and map the latest pointer position directly to the clamped, stepped value each paint. Reverse immediately. Remove easing on the driven axis and keep expensive work off the input path. Limit resistance to decorative stretch beyond an edge. Release may carry bounded inertia on a free surface. Precision values stop exactly. Cancel pending frames on lost capture and stop inertia on re-grab. Check both directions, endpoints and keyboard steps with and without reduced motion.

## Keep coordinates stable

Store annotations relative to the source, including orientation, rather than the display pixels. Invert pan, crop and scale transforms when interpreting input. Offer undo and an accessible list of marks with labels and locations. Verify resize, device rotation, pointer exit, accidental multitouch, keyboard-only operation and cancellation mid-gesture.

## Keep commands reachable across input methods

Make a hover or long-press action reachable from an ordinary control and keyboard. Describe available shortcuts where users discover actions. Scope them to the active region, respect composition and text editing, avoid overriding platform commands and allow single-character shortcuts to be disabled or remapped. A roving focus group has one tab stop and a predictable local movement order. Maintain an accessible name and distinguish focus, tentative movement and committed selection. Check touch cancellation and keyboard escape from every nested mode.

## Support precise changes without continuous input

Provide an editable value, coarse and fine steps, a reset to the recorded default and an understandable boundary response. Expose equivalent controls for zoom, pan, rotation and range endpoints. Keep the inspected point stable through scale changes. For two-ended ranges name each endpoint separately and enforce the allowed ordering without unexpectedly moving the other handle. Check directionality, rounding and returning to the original value.

## Transform a workspace without changing its model

Give each object a stable identity in model space. Compose translation, scale and orientation into one view transform. Apply it to content and selection overlays, invert it for hit testing and keep text upright where needed. Map directional navigation to visible neighbors while retaining the same logical focus after a view change. Fit the changed bounds before clamping the viewport.

Keep a committed edit as a before and after pair. Show both affected locations using distinct outlines or markers, with an equivalent text summary. Keep this history separate from hover and pending edits. Verify the same object can be reached and edited before and after changing orientation, including at a boundary.

## Change only eligible parts

Represent protected objects or properties by stable keys, independent of selection and list order. Snapshot their values and derive the eligible set before applying a transformation. Expose the protection toggle and its state to keyboard and assistive technology. When nothing can change, explain why.

For generated variations, change only eligible values and validate constraints across the combined result. Retain the actual result or a reproducible seed with the input revision. Commit one undo step. Redo restores the same variant. Discard a late generation if its inputs changed. Check no protected value moves during reordering, undo or regeneration.

## Measure a workspace

Convert domain units through the view transform. Keep the origin consistent across axes, rulers and pointer coordinates. Adapt tick spacing to zoom, label major ticks with units and make snapping reversible. Avoid claiming physical accuracy without calibration.

## Navigate related canvases

Store scale and a normalized focal point separately from the content identity. On a page change apply the requested view policy and clamp to new bounds. Offer a fit action computed from available space and a return to the prior view.

## Make a spatial selection

Convert both endpoints to model coordinates. Preview the bounds and affected objects before release. Define containment versus intersection and how modifiers extend selection. Offer keyboard adjustment and cancel back to the previous set.

## Edit a tiled surface

Define cell geometry and hit testing in one coordinate system. Convert pointer positions through the inverse view transform. Interpolate skipped cells during a stroke. Sample the underlying model color independently of overlays. Commit a stroke as one reversible edit.

## Rearrange a workspace

Constrain movement and resizing to usable bounds. Distinguish a click from an intentional drag. Show the proposed geometry and snap target. Provide keyboard steps, cancellation and reset. Save the final geometry and revalidate it against the next viewport.

## Inspect original detail

Provide separate fit and intrinsic-size views. Derive native scale from the original asset dimensions. Keep the inspected point stable when switching and bound panning to the image. Expose the current scale and a keyboard path back to fit.

## Move and scale with touch

Use the distance ratio of two pointers for pinch scaling and their midpoint for the stable anchor. Pan by pointer displacement. Rebase when the active pointer set changes and recover from cancellation. Provide buttons or keyboard equivalents.

## Compare two overlaid views

Align both sources in the same frame and clip one at a movable boundary. Label both sides and preserve the intrinsic ratio. Offer pointer dragging and a named keyboard-adjustable slider. Keep the boundary proportional through resize and zoom.
