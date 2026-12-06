import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { runInNewContext } from 'node:vm';

const markdown = readFileSync(new URL('../knowledge/guides/scroll-patterns/engine.md', import.meta.url), 'utf8');
const [math, engine, pinnedStage] = [...markdown.matchAll(/```js\n([\s\S]*?)\n```/g)]
  .slice(0, 3)
  .map(([, code]) => code.replace(/^import .*;.*$/gm, '').replace(/^export /gm, ''));

function setup(reduced = false) {
  const frames = new Map();
  const listeners = new Set();
  const attributes = new Set();
  const style = { removeProperty: (property) => delete style[property] };
  const title = { style };
  let frameId = 0;
  let top = 0;
  let smoothStarts = 0;
  let smoothStops = 0;
  let smoothFrames = 0;
  const stage = {
    querySelector: () => title,
    setAttribute: (name) => attributes.add(name),
    removeAttribute: (name) => attributes.delete(name),
    getBoundingClientRect: () => ({ top, bottom: top + 2000, height: 2000 }),
  };
  const preference = {
    matches: reduced,
    addEventListener: (event, listener) => listeners.add(listener),
    removeEventListener: (event, listener) => listeners.delete(listener),
  };
  class SmoothScroll {
    constructor() { smoothStarts++; }
    raf() { smoothFrames++; }
    destroy() { smoothStops++; }
  }
  const globals = {
    Lenis: SmoothScroll, // The previous example constructed Lenis implicitly.
    window: { innerHeight: 1000 },
    document: { querySelector: () => stage },
    matchMedia: () => preference,
    requestAnimationFrame: (callback) => {
      frames.set(++frameId, callback);
      return frameId;
    },
    cancelAnimationFrame: (id) => frames.delete(id),
  };
  const api = runInNewContext(`${math}\n${engine}\n${pinnedStage}\n({ startScroll, drive })`, globals);
  return {
    ...api,
    style,
    attributes,
    stage,
    frames,
    listeners,
    createSmoother: () => new SmoothScroll(),
    smoothStats: () => [smoothStarts, smoothStops, smoothFrames],
    changePreference(matches) {
      preference.matches = matches;
      for (const listener of [...listeners]) listener({ matches });
    },
    frame(scroll) {
      top = -scroll;
      const pending = [...frames.values()];
      frames.clear();
      for (const callback of pending) callback(frameId * 16);
    },
  };
}

test('ordinary startup uses native scroll while rendering the authorized scene', () => {
  const scene = setup();
  const stop = scene.startScroll();
  scene.frame(250);
  assert.deepEqual(scene.smoothStats(), [0, 0, 0]);
  assert.match(scene.style.transform, /-1.5vh/);
  assert.equal(scene.attributes.has('data-scroll-active'), true);
  stop();
  assert.equal(scene.style.transform, undefined);
  assert.equal(scene.attributes.has('data-scroll-active'), false);
  assert.equal(scene.frames.size, 0);
  assert.equal(scene.listeners.size, 0);
});

test('initial reduced motion leaves the stage and scroll lifecycle static', () => {
  const scene = setup(true);
  const stop = scene.startScroll({ createSmoother: scene.createSmoother });
  scene.frame(250);
  assert.equal(scene.style.transform, undefined);
  assert.equal(scene.style.opacity, undefined);
  assert.equal(scene.attributes.has('data-scroll-active'), false);
  assert.deepEqual(scene.smoothStats(), [0, 0, 0]);
  assert.equal(scene.frames.size, 0);
  stop();
  assert.equal(scene.listeners.size, 0);
});

test('a preference change cancels running work and can resume the authorized effect', () => {
  const scene = setup();
  const stop = scene.startScroll({ createSmoother: scene.createSmoother });
  scene.frame(250);
  assert.match(scene.style.transform, /-1.5vh/);

  scene.changePreference(true);
  scene.frame(500);
  assert.equal(scene.style.transform, undefined);
  assert.equal(scene.style.opacity, undefined);
  assert.equal(scene.attributes.has('data-scroll-active'), false);
  assert.equal(scene.frames.size, 0);
  assert.deepEqual(scene.smoothStats(), [1, 1, 1]);

  scene.changePreference(false);
  scene.frame(250);
  assert.match(scene.style.transform, /-1.5vh/);
  assert.deepEqual(scene.smoothStats(), [2, 1, 2]);
  stop();
  stop();
  scene.changePreference(false);
  assert.equal(scene.frames.size, 0);
  assert.equal(scene.listeners.size, 0);
  assert.deepEqual(scene.smoothStats(), [2, 2, 2]);
});

test('unsubscribing restores the scene and blocks subsequent updates', () => {
  const scene = setup();
  const stop = scene.startScroll();
  const stage = { ...scene.stage, setAttribute() {}, removeAttribute() {} };
  let rendered = 0;
  let restored = 0;
  const unsubscribe = scene.drive(stage, () => rendered++, () => restored++);
  scene.frame(250);
  unsubscribe();
  scene.frame(500);
  stop();
  assert.equal(rendered, 1);
  assert.equal(restored, 1);
});
