import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import {chromium} from 'playwright';
const root=process.cwd();
const server=http.createServer((req,res)=>{const u=new URL(req.url,'http://localhost');let p=path.resolve(root,'.'+u.pathname);if(!p.startsWith(root+path.sep)){res.writeHead(403).end();return}if(fs.existsSync(p)&&fs.statSync(p).isDirectory())p=path.join(p,'index.html');try{res.writeHead(200,{'Content-Type':{'.html':'text/html','.css':'text/css','.js':'text/javascript','.mjs':'text/javascript'}[path.extname(p)]||'application/octet-stream'});res.end(fs.readFileSync(p))}catch{res.writeHead(404).end()}});
await new Promise(r=>server.listen(0,'127.0.0.1',r));const browser=await chromium.launch({headless:true});
try{
 for(const width of [1280,390]){
  const page=await browser.newPage({viewport:{width,height:900},reducedMotion:'no-preference'});const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:'+server.address().port+'/laboratory/motion/');
  await page.waitForFunction(()=>!!window.__motionStudy);
  const physical=page.locator('#physical');
  await physical.getByRole('radio',{name:'详情'}).click();
  await page.waitForFunction(()=>Math.abs(window.__motionStudy.snapshot().velocity)>.1);
  const snap=await page.evaluate(()=>window.__motionStudy.retarget(0));
  assert.equal(snap.before.value,snap.after.value);assert.equal(snap.before.velocity,snap.after.velocity);
  for(let i=0;i<20;i++){const s=await page.evaluate(i=>window.__motionStudy.retarget(i%3),i);assert.equal(s.before.value,s.after.value);assert.equal(s.before.velocity,s.after.velocity)}
  await physical.getByRole('radio',{name:'分析'}).click();
  await page.waitForFunction(()=>!window.__motionStudy.running());assert.equal(await page.locator('#spring-state').textContent(),'分析');
  await physical.getByRole('radio',{name:'分析'}).focus();await page.keyboard.press('ArrowRight');assert.equal(await physical.getByRole('radio',{name:'详情'}).getAttribute('aria-checked'),'true');
  await page.waitForFunction(()=>!window.__motionStudy.running());
  const b=await physical.getByRole('radio',{name:'详情'}).boundingBox();const a=await physical.getByRole('radio',{name:'概览'}).boundingBox();
  await page.mouse.move(b.x+b.width/2,b.y+b.height/2);await page.mouse.down();await page.mouse.move(a.x+a.width/2,a.y+a.height/2,{steps:12});await page.mouse.up();
  await page.waitForFunction(()=>!window.__motionStudy.running());assert.equal(await physical.getByRole('radio',{name:'概览'}).getAttribute('aria-checked'),'true');
  await page.getByRole('button',{name:'快速反向测试'}).click();await page.waitForTimeout(120);await physical.getByRole('radio',{name:'详情'}).click();await page.waitForTimeout(500);assert.equal(await physical.getByRole('radio',{name:'详情'}).getAttribute('aria-checked'),'true');
  await page.locator('#reduce').check();await physical.getByRole('radio',{name:'分析'}).click();const reduced=await page.evaluate(()=>({state:window.__motionStudy.snapshot(),running:window.__motionStudy.running()}));assert.equal(reduced.state.value,1);assert.equal(reduced.state.velocity,0);assert.equal(reduced.running,false);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2));assert.deepEqual(errors,[]);await page.close();
 }
 console.log('Spring lab pointer, keyboard, retarget, reduced-motion and viewport PASS (headless study)');
}finally{await browser.close();await new Promise(r=>server.close(r))}
