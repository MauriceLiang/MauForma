import assert from 'node:assert/strict';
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
assert.throws(()=>stepSpring(a,-1));console.log('Analytic spring position/velocity continuity PASS (model only)');
