import {createSpring} from '../../resources/implementations/motion/spring.mjs';
const $=s=>document.querySelector(s),names=['概览','分析','详情'];
const media=matchMedia('(prefers-reduced-motion: reduce)'),reduced=()=>media.matches||$('#reduce').checked;
const refs={};let selected=0,sequence=0,raf=0,baselineAnimation=null,drag=null,timers=[],suppressClick=false;
function make(id,label){const el=$(id),indicator=document.createElement('span');indicator.className='indicator';indicator.setAttribute('aria-hidden','true');el.append(indicator);
 const buttons=names.map((name,i)=>{const b=document.createElement('button');b.type='button';b.textContent=name;b.setAttribute('role','radio');b.setAttribute('aria-checked',String(i===0));b.tabIndex=i===0?0:-1;b.addEventListener('click',e=>{if(label==='spring'&&suppressClick)return;set(i,label)});b.addEventListener('keydown',e=>{const key={ArrowLeft:-1,ArrowRight:1,Home:-100,End:100}[e.key];if(key===undefined)return;e.preventDefault();const next=key===-100?0:key===100?2:(i+key+3)%3;set(next,label);buttons[next].focus()});el.append(b);return b});return {el,indicator,buttons}}
refs.baseline=make('#baseline','baseline');refs.spring=make('#physical','spring');
const paint=s=>{refs.spring.indicator.style.transform='translateX('+s.value*100+'%)';$('#position').textContent=s.value.toFixed(3);$('#velocity').textContent=s.velocity.toFixed(3);$('#target').textContent=String(s.target)};
const spring=createSpring({value:0,paint,reduced});
let baseIndex=0,springIndex=0;
function update(which,i){refs[which].buttons.forEach((b,n)=>{b.setAttribute('aria-checked',String(i===n));b.tabIndex=i===n?0:-1});$(which==='baseline'?'#base-state':'#spring-state').textContent=names[i]}
function setBase(i){const e=refs.baseline.indicator;const old=getComputedStyle(e).transform;baselineAnimation?.cancel();e.style.transform='translateX('+i*100+'%)';if(!reduced()&&e.animate){baselineAnimation=e.animate([{transform:old==='none'?'translateX(0%)':old},{transform:e.style.transform}],{duration:300,easing:'cubic-bezier(.22,.74,.22,1)'});}baseIndex=i;update('baseline',i)}
function setSpring(i,v){spring.set(i,v);springIndex=i;update('spring',i)}
function set(i,label){cancelSequence();if(label==='baseline')setBase(i);else setSpring(i);$('#status').textContent=(label==='baseline'?'曲线':'弹簧')+'：'+names[i]}
function cancelSequence(){sequence++;timers.forEach(clearTimeout);timers=[]}
$('#reverse').addEventListener('click',()=>{cancelSequence();const token=sequence;[2,0,2,1,0].forEach((i,n)=>timers.push(setTimeout(()=>{if(token===sequence){setBase(i);setSpring(i);$('#status').textContent='反向测试 '+(n+1)+'/5'}},n*100)))});
$('#reset').addEventListener('click',()=>{cancelSequence();baselineAnimation?.cancel();refs.baseline.indicator.style.transform='translateX(0%)';spring.snap(0);baseIndex=springIndex=0;update('baseline',0);update('spring',0);$('#status').textContent='已重置'});
function onPolicy(){if(reduced()){cancelSequence();baselineAnimation?.cancel();if(drag){const d=drag;drag=null;suppressClick=false;if(bar.hasPointerCapture(d.id))bar.releasePointerCapture(d.id)}spring.snap(springIndex)}}
$('#reduce').addEventListener('change',onPolicy);media.addEventListener('change',onPolicy);
const bar=refs.spring.el;
bar.addEventListener('pointerdown',e=>{if(e.button!==0||reduced())return;const r=bar.getBoundingClientRect();drag={id:e.pointerId,x:e.clientX,slot:(r.width-8)/3,initial:spring.snapshot().value,last:e.clientX,time:performance.now(),velocity:0,moved:false}});
bar.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;const dx=e.clientX-drag.x;if(!drag.moved&&Math.abs(dx)<5)return;if(!drag.moved){drag.moved=true;suppressClick=true;bar.setPointerCapture(e.pointerId);cancelSequence()}const now=performance.now(),dt=Math.max(8,now-drag.time)/1000;drag.velocity=Math.max(-12,Math.min(12,(e.clientX-drag.last)/drag.slot/dt));drag.last=e.clientX;drag.time=now;spring.hold(Math.min(2.08,Math.max(-.08,drag.initial+dx/drag.slot)),drag.velocity)});
function end(e){if(!drag||e.pointerId!==drag.id)return;const d=drag;if(d.moved){const s=spring.snapshot();const v=e.type==='pointercancel'||performance.now()-d.time>100?0:d.velocity;setSpring(Math.max(0,Math.min(2,Math.round(s.value+v*.055))),v);drag=null;if(bar.hasPointerCapture(e.pointerId))bar.releasePointerCapture(e.pointerId);setTimeout(()=>{suppressClick=false},0)}else drag=null}
bar.addEventListener('pointerup',end);bar.addEventListener('pointercancel',end);bar.addEventListener('lostpointercapture',e=>{if(drag?.moved&&drag.id===e.pointerId){const d=drag;drag=null;suppressClick=false;setSpring(springIndex,0)}});
window.addEventListener('pagehide',e=>{cancelSequence();baselineAnimation?.cancel();if(e.persisted){spring.snap(springIndex)}else{spring.destroy();media.removeEventListener('change',onPolicy)}});
window.__motionStudy={snapshot:()=>spring.snapshot(),running:()=>spring.running(),retarget:i=>{const before=spring.snapshot();setSpring(i);return {before,after:spring.snapshot()}}};
