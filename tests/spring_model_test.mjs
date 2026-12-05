import assert from 'node:assert/strict';
import {createRectTransition} from '../resources/implementations/motion/rect-transition.mjs';
import {springState,retarget,stepSpring} from '../resources/implementations/motion/spring.mjs';
for(const [k,c] of [[420,32],[400,40],[400,60]]){
 let s=retarget(springState(),2);
 for(let i=0;i<25;i++)s=stepSpring(s,1/240,k,c);
 const before=s;s=retarget(s,0);
 assert.equal(s.value,before.value);assert.equal(s.velocity,before.velocity);
 for(let i=0;i<1000;i++)s=stepSpring(s,1/240,k,c);
 assert.ok(Math.abs(s.value)<1e-5&&Math.abs(s.velocity)<1e-4);
}
const a=retarget(springState(),1),b=stepSpring(a,.04),c=stepSpring(stepSpring(a,.02),.02);
assert.ok(Math.abs(b.value-c.value)<1e-12&&Math.abs(b.velocity-c.velocity)<1e-12);
assert.throws(()=>stepSpring(a,-1));

const callbacks = new Map();
let nextFrame = 0;
globalThis.requestAnimationFrame = callback => {
  const frame = ++nextFrame;
  callbacks.set(frame, callback);
  return frame;
};
globalThis.cancelAnimationFrame = frame => callbacks.delete(frame);
const element = {
  style: { removeProperty(property) { delete this[property]; } },
  dataset: {},
};
const motion = createRectTransition(element);
const source = {x: 10, y: 12, width: 70, height: 32};
const target = {x: 30, y: 80, width: 120, height: 80};
for (const [from, to, velocity] of [
  [null, target],
  [source, {...target, width: 0}],
  [{...source, x: NaN}, target],
  [source, {...target, y: Infinity}],
  [source, target, {width: Infinity}],
]) {
  motion.start(source, target);
  assert.equal(callbacks.size, 1);
  motion.start(from, to, velocity);
  assert.equal(callbacks.size, 0, 'unusable geometry must release the animation frame');
  assert.equal(element.style.transform, undefined);
  assert.equal(element.dataset.geometryMoving, undefined);
}
console.log('Analytic spring continuity and invalid geometry fallback PASS (model only)');
