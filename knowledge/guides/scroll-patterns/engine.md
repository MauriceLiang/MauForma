<!-- Adapted MIT-licensed implementation; notice in resources/references/scroll-patterns-mit-license.txt. Read the scene guide first; examples are illustrative, not mandatory defaults. -->

# The scroll engine

Use one `requestAnimationFrame` loop to coordinate the approved scroll scenes. Document scrolling
and links work natively by default. A scene reads its scroll position and writes continuous values
to its elements without a framework render on each frame.

## Helpers

```js
// scroll-math.js
export const clamp = (v, min = 0, max = 1) => Math.min(max, Math.max(min, v));
export const lerp = (a, b, t) => a + (b - a) * t;
/** Where v sits between a and b, clamped to 0–1. The unit every beat is written in. */
export const range = (v, a, b) => clamp((v - a) / (b - a));
export const smoothstep = (t) => t * t * (3 - 2 * t);
export const easeOutCubic = (t) => 1 - (1 - t) ** 3;

/**
 * Progress through a tall section whose child is position: sticky.
 * 0 when the section's top meets the viewport top, 1 when the pinned child is about to unpin.
 */
export function pinProgress(el) {
  const rect = el.getBoundingClientRect();
  const vh = window.innerHeight;
  return { p: clamp(-rect.top / Math.max(1, rect.height - vh)), rect, vh };
}
```

## The loop

```js
// scroll-engine.js
import { pinProgress } from './scroll-math.js';

const subscribers = new Set();
let smoother;
let stopScroll;

/** Start once after client mount. Supply a smoother only for an approved enhancement. */
export function startScroll({ createSmoother } = {}) {
  if (stopScroll) return stopScroll;
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  let raf;
  let running = false;

  const loop = (time) => {
    raf = requestAnimationFrame(loop);
    smoother?.raf(time);
    subscribers.forEach((subscription) => {
      if (running) subscription.frame(time);
    });
  };
  const pause = () => {
    if (!running) return;
    running = false;
    cancelAnimationFrame(raf);
    smoother?.destroy();
    smoother = undefined;
    subscribers.forEach((subscription) => subscription.reset());
  };
  const syncPreference = () => {
    if (preference.matches) {
      pause();
    } else if (!running) {
      smoother = createSmoother?.();
      running = true;
      raf = requestAnimationFrame(loop);
    }
  };

  const stop = () => {
    if (stopScroll !== stop) return;
    preference.removeEventListener('change', syncPreference);
    pause();
    stopScroll = undefined;
  };
  stopScroll = stop;
  preference.addEventListener('change', syncPreference);
  syncPreference();
  return stop;
}

export function onFrame(render, restore = () => {}) {
  let rendered = false;
  const subscription = {
    frame(time) {
      rendered = true;
      render(time);
    },
    reset() {
      if (!rendered) return;
      rendered = false;
      restore();
    },
  };
  subscribers.add(subscription);
  return () => {
    subscribers.delete(subscription);
    subscription.reset();
  };
}

/** Render progress only near the viewport and restore the static view on pause or teardown. */
export function drive(section, render, restore = () => {}) {
  let enhanced = false;
  let last;
  return onFrame(() => {
    if (!enhanced) {
      enhanced = true;
      section.setAttribute('data-scroll-active', '');
    }
    const { p, rect, vh } = pinProgress(section);
    if (last === undefined && (rect.bottom < 0 || rect.top > vh)) return;
    if (last !== undefined && Math.abs(p - last) < 0.00005) return;
    last = p;
    render(p, rect, vh);
  }, () => {
    enhanced = false;
    last = undefined;
    section.removeAttribute('data-scroll-active');
    restore();
  });
}

/** Leave ordinary anchors native. Use this helper for programmatic scrolling when needed. */
export function scrollToTarget(hashOrY) {
  const target = typeof hashOrY === 'number' ? hashOrY : document.querySelector(hashOrY);
  if (target == null) return;
  if (smoother) smoother.scrollTo(target, { duration: 1.6 });
  else if (typeof target === 'number') window.scrollTo({ top: target });
  else target.scrollIntoView();
}
```

With an approved, already integrated smoother, pass `startScroll({ createSmoother })`. The
factory must return an adapter with `raf`, `destroy` and `scrollTo`. Configure that adapter to use
this loop. The ordinary `startScroll()` entry point uses the platform scroll behavior.

## A pinned stage

```html
<section class="stage" id="earthrise" style="--stage-travel: 440svh">
  <div class="stage__pin">
    <h2 class="title">Earthrise</h2>
    <p>See the Earth appear over the lunar horizon.</p>
  </div>
</section>
```

```css
.stage { position: relative; }
.stage[data-scroll-active] { height: var(--stage-travel, auto); }
.stage[data-scroll-active] > .stage__pin { position: sticky; top: 0; height: 100svh; overflow: hidden; }
```

```js
import { drive } from './scroll-engine.js';
import { easeOutCubic, range } from './scroll-math.js';

const stage = document.querySelector('#earthrise');
const title = stage.querySelector('.title');

const stopScene = drive(stage, (p) => {
  const tIn = easeOutCubic(range(p, 0.08, 0.24));
  const tOut = range(p, 0.42, 0.52);
  title.style.opacity = String(tIn * (1 - tOut));
  title.style.transform = `translate3d(0, ${-p * 6}vh, 0)`;
}, () => {
  title.style.removeProperty('opacity');
  title.style.removeProperty('transform');
});
```

The stage is in document flow with readable content before mount and with reduced motion. Add
effect-only styles under `[data-scroll-active]`. The third argument to `drive` restores any inline
styles or text changed by the scene. Preserve previous values where the scene edits existing
inline styles. Combine coordinated tracks for a pinned section in one `drive` callback. Use the
returned `stopScene` in the section's teardown.

## Write beats as windows

A section's choreography is a list of **windows of progress**, written once at the top of the file
with a comment per beat. Change a window and you know exactly which beat moved.

```js
// 0.00–0.18  dust clears off the lens
// 0.04–0.50  the subject climbs into frame
// 0.10–0.50  the title resolves
// 0.70–1.00  everything lifts away; the ground's apron fills the screen
const BEATS = { dust: [0, 0.18], rise: [0.04, 0.5], title: [0.1, 0.5], exit: [0.7, 1] };
```

Inside a window, ease with `easeOutCubic` (arrives and settles) or `smoothstep` (eases both ends).
Never add a CSS `transition` to a property the loop writes: the two fight and the motion lags.

## Discrete changes

When scroll crosses into a new step (a new leg, a new chapter label), update the DOM **only when the
index changes**, not every frame:

```js
const staticLabel = label.textContent;
let current = -1;
const stopSteps = drive(section, (p) => {
  const step = Math.min(STEPS.length - 1, Math.floor(range(p, 0.06, 0.92) * STEPS.length));
  if (step !== current) {
    current = step;
    label.textContent = STEPS[step].title;
  }
}, () => {
  current = -1;
  label.textContent = staticLabel;
});
```

## In React and Next.js

- Call `startScroll()` once in a top-level `useEffect` and return its stop function.
- Each section subscribes in its own `useEffect` with `drive(ref.current, render, restore)` and
  returns its cleanup function. Use scoped refs for the stage and its animated elements.
- `useState` only for discrete steps, set only when the index changes (as above).
- Next.js App Router: the engine and every scroll section are client components (`'use client'`).
  Start the loop in a client component mounted once in the root layout.

## Pitfalls

- **Sticky dies under `overflow: hidden`.** Any ancestor with `overflow: hidden | auto | scroll`
  becomes the scroll container and the pin stops pinning. To stop sideways scroll, put
  `overflow-x: clip` on `html, body`: it clips without creating a scroll container.
- **A `transform` on an ancestor** also changes what `position: sticky` and `fixed` attach to.
- **Use `svh` for stage heights** (`440svh`), not `vh`, so mobile browser bars don't change the
  stage length mid-scroll. The pinned child uses `100svh`.
- **Don't read layout inside a write.** Read every rect first, then write every style, within a frame.
- **Reduced motion keeps native scrolling and all content.** The sample pauses its frame loop,
  destroys optional smoothing and restores active scenes when the preference changes. Scene
  registrations remain available to resume the approved enhancement when motion is allowed.
  Check the initial preference, runtime changes, unmount and native link/keyboard behavior on
  the actual scroll container.
