/**
 * Scalar analytic damped spring with explicit position/velocity state.
 * The closed-form regimes follow Glisse's MIT-licensed spring reference:
 * resources/vendor/glisse/src/internal/spring.ts (Kelvin Zhang, see resources/vendor/glisse/LICENSE).
 * This independent adapter adds deterministic stepping and cancellable lifecycle.
 */
export function springState(value=0){return {value,target:value,velocity:0}}
export function retarget(state,target,velocity){
 if(!Number.isFinite(target)||velocity!==undefined&&!Number.isFinite(velocity))throw new Error('Invalid spring target');
 return {...state,target,velocity:velocity===undefined?state.velocity:velocity};
}
export function stepSpring(s,dt,k=420,c=32){
 if(![s.value,s.target,s.velocity,dt,k,c].every(Number.isFinite)||dt<0||k<=0||c<=0)throw Error('Invalid spring parameters');
 const x=s.value-s.target,v=s.velocity,h=c/2,d=h*h-k;
 let value,velocity;
 if(Math.abs(d)<1e-7){
  const e=Math.exp(-h*dt),b=v+h*x;value=s.target+e*(x+b*dt);velocity=e*(v-h*b*dt);
 }else if(d>0){
  const q=Math.sqrt(d),r1=-h+q,r2=-h-q,a=(v-r2*x)/(r1-r2),b=x-a;
  value=s.target+a*Math.exp(r1*dt)+b*Math.exp(r2*dt);velocity=a*r1*Math.exp(r1*dt)+b*r2*Math.exp(r2*dt);
 }else{
  const q=Math.sqrt(-d),e=Math.exp(-h*dt),co=Math.cos(q*dt),si=Math.sin(q*dt);
  value=s.target+e*(x*co+(v+h*x)*si/q);velocity=e*(v*co-(h*v+k*x)*si/q);
 }
 return {...s,value,velocity};
}
export function createSpring({value=0,stiffness=420,damping=32,paint,reduced=()=>false}){
 let state=springState(value),frame=0,last=0,disposed=false;
 function draw(){paint({...state})}
 function stop(){if(frame)cancelAnimationFrame(frame);frame=0;last=0}
 function snap(target=state.target){stop();state=springState(target);draw()}
 function tick(now){
  frame=0;if(disposed)return;
  if(reduced()||document.hidden){snap();return}
  const dt=Math.max(0,Math.min(.05,(now-last)/1000));last=now;
  state=stepSpring(state,dt,stiffness,damping);
  if(Math.abs(state.target-state.value)<.001&&Math.abs(state.velocity)<.005){snap();return}
  draw();frame=requestAnimationFrame(tick);
 }
 function set(target,velocity){
  if(disposed)return;
  state=retarget(state,target,velocity);
  if(reduced()||document.hidden){snap(target);return}
  if(!frame){last=performance.now();frame=requestAnimationFrame(tick)}
 }
 function hold(value,velocity=0){stop();state={value,target:value,velocity};draw()}
 const onHidden=()=>{if(document.hidden&&!disposed)snap()};
 document.addEventListener('visibilitychange',onHidden);
 draw();
 return {set,hold,snap,snapshot:()=>({...state}),running:()=>!!frame,destroy(){disposed=true;stop();document.removeEventListener('visibilitychange',onHidden)}};
}
