#!/usr/bin/env node
// Generate original procedural video from canvas using an already installed Playwright.
import { chromium } from 'playwright';
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const dest=process.argv[2]||fileURLToPath(new URL('../../laboratory/examples/creative-scenes/shared/ambient.webm',import.meta.url));
const browser=await chromium.launch({headless:true});
try {
 const page=await browser.newPage();
 const bytes=await page.evaluate(async()=>{
  const c=document.createElement('canvas');c.width=960;c.height=640;document.body.append(c);const x=c.getContext('2d');
  const type=['video/webm;codecs=vp8','video/webm'].find(t=>MediaRecorder.isTypeSupported(t));if(!type)throw Error('WebM recording unsupported');
  const stream=c.captureStream(24), recorder=new MediaRecorder(stream,{mimeType:type,videoBitsPerSecond:900000}),chunks=[];
  const done=new Promise((ok,no)=>{recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};recorder.onstop=ok;recorder.onerror=no});
  const draw=t=>{const w=c.width,h=c.height,g=x.createRadialGradient(w*(.61+Math.sin(t)*.09),h*.46,10,w*.6,h*.48,w*.77);g.addColorStop(0,'#b6a37d');g.addColorStop(.27,'#557a76');g.addColorStop(1,'#142428');x.fillStyle=g;x.fillRect(0,0,w,h);x.save();x.translate(w*.68,h*.5);x.rotate(-.4+Math.sin(t)*.16);for(let i=0;i<5;i++){x.strokeStyle='rgba(225,214,182,'+(.54-i*.07)+')';x.lineWidth=1.4;x.beginPath();x.ellipse(0,0,220-i*25,140-i*14,0,0,Math.PI*2);x.stroke()}x.restore()};
  draw(0);recorder.start();const start=performance.now();await new Promise(ok=>{function tick(now){const elapsed=now-start;draw(Math.min(1,elapsed/3000)*Math.PI*2);if(elapsed<3000)requestAnimationFrame(tick);else ok()}requestAnimationFrame(tick)});recorder.stop();await done;stream.getTracks().forEach(t=>t.stop());return Array.from(new Uint8Array(await new Blob(chunks,{type}).arrayBuffer()));
 });if(bytes.length<1000)throw Error('Empty generated clip');writeFileSync(dest,Buffer.from(bytes));console.log('Generated original clip:',dest,bytes.length,'bytes');
} finally {await browser.close()}
