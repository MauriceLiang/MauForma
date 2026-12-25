# Three decisions from one print collection · 纸间

Open any study directly in a browser. Three fictional editions share the same names, dimensions, print runs and original SVG plates in [prints.js](prints.js). All state stays in the page. These are simulated tasks with no production connections.

| Study | What determines the layout | Try to break it |
| --- | --- | --- |
| [Gallery · 展厅](gallery.html) | Width follows the edition dimensions. The common baseline shows scale without cropping the artwork. | Sort by area. Open 深潭, dismiss with Escape and check focus. From the detail enter the studio, then return. Check order and selection. |
| [Studio · 套色台](studio.html) | Ink layers and the paper own the canvas. Registration moves one plate relative to the other. | Shift the second plate by half a millimeter. Hide the first. Switch works and back, then export the isolated plate. Disable both and check export is unavailable. Reload clears adjustments. |
| [Schedule · 排程](queue.html) | A minute occupies the same width across jobs. The shift boundary and each delivery deadline answer different questions. | Start at 08:00 and move 花期 ahead of 深潭. All jobs should now meet their deadlines. Reset to 08:30 and see the missed handoff. Change order alone and verify total run time stays fixed. |

The gallery needs accurate sizes, the studio needs registration and the schedule needs actual durations. Swap the arrangements mentally. A grid of equally cropped thumbnails obscures scale. A gallery wall makes it hard to register ink layers. Beautiful pictures in a schedule cannot establish which job is late. Transfer the reasoning to the next product, leaving this palette and typography here.

The studio keeps the proof in place as the tool area scrolls. At phone width, move the second plate and reset it without scrolling back to the artwork. Run `node tests/live_preview_browser_smoke.mjs` from the repository root for matched viewport captures. Supply another checkout path and a distinct output directory to replay against a previous build. Review the image, focus and printed units together. A visible rectangle alone cannot prove alignment.

The mobile schedule repeats time labels where the desktop column headings disappear. This costs a little height and prevents confusing the assigned slot with the delivery deadline. Rendering the texts intact matters more than matching desktop row height.

## Component and motion studies

These standalone pages share [control styles](../controls.css). Radio groups expose three short choices directly. The form elements own arrow keys, keyboard focus and checked state. The two switches have independent effects. Moving the slider positions one ink layer immediately, leaving the rest of the SVG mounted. Export uses the current plate values even during a fade. In a product with a component suite, use its equivalent controls and theme.

[Movement](movement.js) takes the rendered positions of works and jobs before a reorder. The same edition moves in the schedule and its corresponding row. Reverse the order before it settles and compare with reduced motion. A job retains its color and identity. The numbers and focus reflect the new order immediately.
