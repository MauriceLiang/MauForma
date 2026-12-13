/* Original, dependency-free scene reference implementation. No third-party media. */
(()=>{'use strict';
const reduced=matchMedia('(prefers-reduced-motion: reduce)');const clean=[];let raf=0,queued=false;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));const smooth=x=>{x=clamp(x);return x*x*(3-2*x)};
function on(el,event,fn,opts){el.addEventListener(event,fn,opts);clean.push(()=>el.removeEventListener(event,fn,opts))}
const stages=[...document.querySelectorAll('[data-stage]')];const reelStage=document.querySelector('[data-reel-stage]');let visible=true;
function fit(c){const r=c.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,1.5),w=Math.max(1,Math.round(r.width*d)),h=Math.max(1,Math.round(r.height*d));if(c.width!==w||c.height!==h){c.width=w;c.height=h}return [w,h]}
function sceneFrame(ctx,w,h,index){let t=index/119;const x=w*(w<h?.62:.73),y=h*.43,scale=Math.min(w,h)*(.22+.15*smooth(t));const g=ctx.createRadialGradient(x,y,scale*.05,x,y,Math.max(w,h)*.7);g.addColorStop(0,'#52645f');g.addColorStop(.5,'#222f30');g.addColorStop(1,'#121819');ctx.fillStyle=g;ctx.fillRect(0,0,w,h);ctx.save();ctx.translate(x,y);ctx.rotate(-.35+t*.8);ctx.scale(scale,scale);ctx.strokeStyle='#bda570';ctx.lineWidth=.12;ctx.beginPath();ctx.roundRect(-.28,-2,.56,4,.14);ctx.stroke();ctx.fillStyle='#303e3f';ctx.beginPath();ctx.arc(0,0,1.05,0,Math.PI*2);ctx.fill();ctx.strokeStyle='#c9b681';ctx.lineWidth=.055;ctx.stroke();ctx.strokeStyle='#b1c1b8';for(let i=0;i<60;i++){const a=i*Math.PI/30;ctx.lineWidth=i%5===0?.024:.009;ctx.beginPath();ctx.moveTo(Math.cos(a)*.89,Math.sin(a)*.89);ctx.lineTo(Math.cos(a)*(i%5===0?.72:.82),Math.sin(a)*(i%5===0?.72:.82));ctx.stroke()}ctx.lineWidth=.045;ctx.strokeStyle='#f3e8cc';for(const [a,len] of [[t*3-2.2,.57],[t*6+.6,.76]]){ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(Math.cos(a)*len,Math.sin(a)*len);ctx.stroke()}ctx.fillStyle='#d1bb80';ctx.beginPath();ctx.arc(0,0,.065,0,7);ctx.fill();ctx.restore()}
const filmCache=new Map();let filmSize='';
function film(c,p){const [w,h]=fit(c),keySize=w+'x'+h;if(keySize!==filmSize){filmCache.clear();filmSize=keySize}
const t=p<.28?smooth(p/.28)*.25:p<.45?.25:p<.73?.25+smooth((p-.45)/.28)*.65:p<.88?.90:.90+smooth((p-.88)/.12)*.10;
const i=Math.round(t*119);if(!filmCache.has(i)){const frame=document.createElement('canvas');frame.width=w;frame.height=h;sceneFrame(frame.getContext('2d'),w,h,i);filmCache.set(i,frame);while(filmCache.size>4)filmCache.delete(filmCache.keys().next().value)}
c.getContext('2d').drawImage(filmCache.get(i),0,0);c.dataset.frame=String(i)}
function drawStage(stage, rect) {
  const progress = reduced.matches ? 0 : clamp(-rect.top / Math.max(1, rect.height - innerHeight));
  stage.dataset.progress = progress.toFixed(4);
  const bar = stage.querySelector('.progress span');
  if (bar) bar.style.width = progress * 100 + '%';
  const canvas = stage.querySelector('canvas');
  if (canvas) film(canvas, progress);
  for (const layer of stage.querySelectorAll('[data-depth]')) {
    layer.style.transform = 'translateY(' + (-progress * Number(layer.dataset.depth) * 110) + 'px)';
  }
  const text = stage.querySelector('[data-beat]');
  if (text) {
    const beats = JSON.parse(text.dataset.beat);
    const index = Math.min(beats.length - 1, Math.floor(progress * beats.length));
    if (text.textContent !== beats[index]) text.textContent = beats[index];
  }
}
function update() {
  queued = false;
  if (!visible) return;
  for (const stage of stages) {
    const rect = stage.getBoundingClientRect();
    const onScreen = rect.bottom >= 0 && rect.top <= innerHeight;
    const endpoint = !reduced.matches && rect.bottom < 0 ? 1 : 0;
    const previous = stage.dataset.progress;
    // A jump can take a painted stage past the viewport between two frames.
    if (onScreen || (previous !== undefined && Number(previous) !== endpoint)) drawStage(stage, rect);
  }
  const route = document.querySelector('[data-route]');
  if (route) {
    const box = route.getBoundingClientRect();
    const progress = reduced.matches ? 1 : clamp((innerHeight - box.top) / (innerHeight + box.height * .3));
    route.querySelector('path').style.strokeDashoffset = String(1 - progress);
    route.dataset.progress = progress.toFixed(4);
  }
  if (reelStage) {
    const track = reelStage.querySelector('[data-reel]');
    const rect = reelStage.getBoundingClientRect();
    const progress = clamp(-rect.top / Math.max(1, rect.height - innerHeight));
    const travel = Math.max(0, track.scrollWidth - reelStage.querySelector('.reel-pin').clientWidth + Math.min(innerWidth * .05, 80));
    track.style.transform = reduced.matches || innerWidth <= 760 ? 'none' : 'translateX(' + (-travel * progress) + 'px)';
    reelStage.dataset.progress = progress.toFixed(4);
  }
}
function schedule(){if(!queued){queued=true;raf=requestAnimationFrame(update)}}
function mode(){for(const el of stages)el.classList.toggle('is-active',!reduced.matches);if(reelStage)reelStage.classList.toggle('is-active',!reduced.matches&&innerWidth>760);schedule()}
on(window,'scroll',schedule,{passive:true});on(window,'resize',mode);on(reduced,'change',mode);on(document,'visibilitychange',()=>{visible=!document.hidden;if(visible)schedule()});mode();
for(const group of document.querySelectorAll('[data-tabs]')){const buttons=[...group.querySelectorAll('button')],out=document.querySelector('[data-feature-detail]');for(const b of buttons)on(b,'click',()=>{buttons.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));out.textContent=b.dataset.detail})}
for(const media of document.querySelectorAll('[data-film]')){const video=media.querySelector('video'),button=media.querySelector('button');let requested=false;
const set=()=>{button.textContent=video.paused?'Play film':'Pause film';button.setAttribute('aria-pressed',String(!video.paused))};
const ready=()=>{media.dataset.video='ready';if(!reduced.matches&&!requested)video.play().catch(()=>{});set()};
on(video,'canplay',ready);if(video.readyState>=2)ready();
on(video,'play',set);on(video,'pause',set);on(video,'error',()=>{media.dataset.video='poster';button.hidden=true});on(button,'click',()=>{requested=true;if(video.paused)video.play().catch(()=>{});else video.pause()});on(reduced,'change',()=>{if(reduced.matches)video.pause()});on(document,'visibilitychange',()=>{if(document.hidden)video.pause()});on(window,'pagehide',()=>video.pause());}
function webgl(canvas,type){const wrap=canvas.parentElement;const gl=canvas.getContext('webgl2',{alpha:false,antialias:true});if(!gl){wrap.dataset.renderer='fallback';return}
const vs=type==='elastic'?'#version 300 es\nprecision highp float; in vec2 a; uniform vec2 uDrag,uAnchor; out vec2 v; void main(){v=a;float f=exp(-5.0*dot(a-uAnchor,a-uAnchor));gl_Position=vec4(a*.69+uDrag*f,0.,1.);}':'#version 300 es\nin vec2 a;out vec2 v;void main(){v=a;gl_Position=vec4(a,0.,1.);}';
const fs=type==='elastic'?'#version 300 es\nprecision highp float;in vec2 v;out vec4 color;uniform float uTime;uniform float uAspect;uniform float uMode;void main(){float r=length(v);if(r>1.)discard;vec3 c=mix(vec3(.12,.36,.38),vec3(.91,.72,.49),clamp(1.-length(v-vec2(-.35,.35)),0.,1.));float grid=abs(sin(v.x*35.)*sin(v.y*35.));c+=.055*smoothstep(.86,1.,grid);c=mix(c,c.bgr,uMode*.55);color=vec4(c,1.);}':'#version 300 es\nprecision highp float;in vec2 v;out vec4 color;uniform float uTime,uAspect,uMode;uniform vec2 uDrag;void main(){vec2 p=v*vec2(uAspect,1.);float t=uTime*.20;vec2 q=p+vec2(sin(p.y*2.+t),cos(p.x*1.4-t))*.22;float a=exp(-1.9*dot(q-vec2(-.4,.15)-uDrag*.5,q-vec2(-.4,.15)-uDrag*.5));float b=exp(-2.6*dot(q-vec2(.55,-.3),q-vec2(.55,-.3)));vec3 col=vec3(.035,.065,.075)+a*vec3(.12,.40,.44)+b*vec3(.68,.37,.16);color=vec4(col,1.);}';
const shaders=[];let program,buffer;
try{for(const [kind,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const s=gl.createShader(kind);shaders.push(s);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s))}program=gl.createProgram();shaders.forEach(s=>gl.attachShader(program,s));gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
const verts=[];if(type==='elastic'){const n=42;for(let y=0;y<n;y++)for(let x=0;x<n;x++){const a=-1+2*x/n,b=-1+2*y/n,c=a+2/n,d=b+2/n;verts.push(a,b,c,b,a,d,a,d,c,b,c,d)}}else verts.push(-1,-1,1,-1,-1,1,-1,1,1,-1,1,1);
gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(verts),gl.STATIC_DRAW);gl.useProgram(program);const loc=gl.getAttribLocation(program,'a');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
const uniforms=Object.fromEntries(['uDrag','uAnchor','uTime','uAspect','uMode'].map(k=>[k,gl.getUniformLocation(program,k)]));let frame=0,active=true,onscreen=true,last=0,elapsed=0,dragging=false,target=[0,0],pos=[0,0],velocity=[0,0],anchor=[0,0],variant=0,origin=[0,0];
function paint(now){frame=0;if(!active||!onscreen||document.hidden)return;const dt=Math.min(.033,(now-(last||now))/1000);last=now;if(!reduced.matches){elapsed+=dt;for(let i=0;i<2;i++){velocity[i]+=(target[i]-pos[i])*85*dt;velocity[i]*=Math.exp(-12*dt);pos[i]+=velocity[i]*dt}}else{pos=[...target];velocity=[0,0]}
const [w,h]=fit(canvas);gl.viewport(0,0,w,h);gl.clearColor(.05,.09,.10,1);gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform2fv(uniforms.uDrag,pos);gl.uniform2fv(uniforms.uAnchor,anchor);gl.uniform1f(uniforms.uTime,elapsed);gl.uniform1f(uniforms.uAspect,w/h);gl.uniform1f(uniforms.uMode,variant);gl.drawArrays(gl.TRIANGLES,0,verts.length/2);wrap.dataset.renderer='webgl2';wrap.classList.add('has-webgl');canvas.dataset.drag=pos.map(x=>x.toFixed(3)).join(',');canvas.dataset.variant=String(variant);if(!reduced.matches&&(type==='shader'||dragging||Math.hypot(...velocity)>.001||Math.hypot(target[0]-pos[0],target[1]-pos[1])>.001))wake()}
function wake(){if(active&&onscreen&&!document.hidden&&!frame)frame=requestAnimationFrame(paint)}
function point(e){const r=canvas.getBoundingClientRect();return [(e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2]}
on(canvas,'pointerdown',e=>{if(type!=='elastic')return;dragging=true;origin=point(e);anchor=origin.map(x=>clamp(x/.69,-1,1));canvas.setPointerCapture(e.pointerId);wake()});
on(canvas,'pointermove',e=>{const p=point(e);if(type==='shader')target=p.map(x=>x*.5);else if(dragging)target=p.map((x,i)=>clamp(x-origin[i],-.6,.6));wake()});
function release(){dragging=false;target=[0,0];wake()}on(canvas,'pointerup',release);on(canvas,'pointercancel',release);on(canvas,'lostpointercapture',release);on(canvas,'pointerleave',()=>{if(type==='shader')release()});
on(canvas,'keydown',e=>{const dirs={ArrowLeft:[-.3,0],ArrowRight:[.3,0],ArrowUp:[0,.3],ArrowDown:[0,-.3],Escape:[0,0]};if(e.key in dirs){e.preventDefault();target=dirs[e.key];wake()}});
for(const button of document.querySelectorAll('[data-variant]'))if(button.tagName==='BUTTON')on(button,'click',()=>{variant=Number(button.dataset.variant);document.querySelectorAll('button[data-variant]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));wake()});
const reset=document.querySelector('[data-reset]');if(reset)on(reset,'click',release);on(window,'resize',wake);on(reduced,'change',()=>{release();wake()});on(document,'visibilitychange',()=>{last=0;wake()});
const observer=new IntersectionObserver(entries=>{onscreen=entries[0].isIntersecting;last=0;if(onscreen)wake();else if(frame){cancelAnimationFrame(frame);frame=0}});observer.observe(canvas);
function dispose(){if(!active)return;active=false;cancelAnimationFrame(frame);observer.disconnect();gl.deleteBuffer(buffer);gl.deleteProgram(program);shaders.forEach(s=>gl.deleteShader(s))}
on(canvas,'webglcontextlost',e=>{e.preventDefault();wrap.dataset.renderer='fallback';wrap.classList.remove('has-webgl');dispose()});clean.push(dispose);wake()
}catch(e){wrap.dataset.renderer='fallback';wrap.classList.remove('has-webgl');if(buffer)gl.deleteBuffer(buffer);if(program)gl.deleteProgram(program);shaders.forEach(s=>gl.deleteShader(s))}}
for(const canvas of document.querySelectorAll('[data-webgl]'))webgl(canvas,canvas.dataset.webgl);
on(window,'pagehide',e=>{if(e.persisted)return;cancelAnimationFrame(raf);filmCache.clear();while(clean.length)clean.pop()()});
})();