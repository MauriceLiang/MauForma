import { retarget, springState, stepSpring } from './spring.mjs';

const axes = ['x', 'y', 'width', 'height'];

/**
 * Drive one dedicated, top-left-origin transform wrapper between measured
 * viewport rectangles. Call clear before measuring the next untransformed
 * destination and snap when the coordinate space changes outside navigation.
 */
export function createRectTransition(element, { onRetarget = () => {} } = {}) {
  let springs = [];
  let destination;
  let frame = null;
  let previousTime;

  function clear() {
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null;
    springs = [];
    element.style.removeProperty('transform');
    delete element.dataset.geometryMoving;
  }

  function paint() {
    const [x, y, width, height] = springs.map(({ value }) => value);
    const { x: left, y: top, width: w, height: h } = destination;
    element.style.transform = `translate(${x - left}px, ${y - top}px) scale(${Math.max(1, width) / w}, ${Math.max(1, height) / h})`;
  }

  function tick(time) {
    const elapsed = Math.max(0, Math.min(.05, (time - previousTime) / 1000));
    previousTime = time;
    springs = springs.map(state => stepSpring(state, elapsed, 520, 42));
    if (springs.every(state => Math.abs(state.value - state.target) < 0.2 && Math.abs(state.velocity) < 4)) {
      clear();
      return;
    }
    paint();
    frame = requestAnimationFrame(tick);
  }

  function velocity() {
    return Object.fromEntries(axes.map((axis, i) => [axis, springs[i]?.velocity ?? 0]));
  }

  function start(from, to, inherited = {}) {
    clear();
    if (!from || !to) return;
    if (axes.every(axis => Math.abs(from[axis] - to[axis]) < 0.05 && Math.abs(inherited[axis] ?? 0) < 0.05)) return;
    destination = to;
    springs = axes.map(axis => retarget(springState(from[axis]), to[axis], inherited[axis] ?? 0));
    element.dataset.geometryMoving = '';
    paint();
    onRetarget({ from, to, inherited, appliedVelocity: velocity() });
    previousTime = performance.now();
    frame = requestAnimationFrame(tick);
  }

  return { start, clear, velocity };
}
