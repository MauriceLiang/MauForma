import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { createServer } from 'node:http';
import { readFileSync, mkdirSync, existsSync, statSync } from 'node:fs';
import { resolve, extname, sep, join } from 'node:path';
import { spawnSync, execFile } from 'node:child_process';
import { promisify } from 'node:util';
const root=resolve('examples/creative-scenes');
const gen=spawnSync(process.execPath,['scripts/generate_creative_media.mjs'],{encoding:'utf8',timeout:60000});
assert.equal(gen.status,0,gen.stdout+'\n'+gen.stderr);
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.webm':'video/webm'};
const server=createServer((req,res)=>{let path=resolve(root,'.'+new URL(req.url,'http://localhost').pathname);if(!path.startsWith(root+sep))return res.writeHead(403).end();if(existsSync(path)&&statSync(path).isDirectory())path=join(path,'index.html');if(!existsSync(path))return res.writeHead(404).end();res.writeHead(200,{'Content-Type':mime[extname(path)]||'application/octet-stream'});res.end(readFileSync(path))});
await new Promise(ok=>server.listen(0,'127.0.0.1',ok));const origin='http://127.0.0.1:'+server.address().port;
const catalog=JSON.parse(readFileSync('assets/creative-scene-catalog.json','utf8')).cases;
const out=resolve('creative-scene-browser-artifacts');mkdirSync(out,{recursive:true});
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
 for(const item of catalog){
  for(const view of [{name:'desktop',width:1440,height:900},{name:'mobile',width:390,height:844},{name:'reduced',width:390,height:844,reducedMotion:'reduce'}]){
   const page=await browser.newPage({viewport:{width:view.width,height:view.height},reducedMotion:view.reducedMotion||'no-preference'});
   const errors=[];page.on('pageerror',e=>errors.push(String(e)));const failed=[];page.on('response',r=>{if(r.status()>=400)failed.push(r.url())});
   await page.goto(origin+'/'+item.id+'/',{waitUntil:'load'});
   assert.ok(await page.locator('h1,h2').first().isVisible(),item.id);
   await page.waitForTimeout(100);
   if(item.requires_video){await page.locator('video').evaluate(v=>v.readyState>=2?Promise.resolve():new Promise((ok,no)=>{v.addEventListener('canplay',ok,{once:true});setTimeout(()=>no(Error('video not playable')),5000)}));if(view.name==='reduced')assert.equal(await page.locator('video').evaluate(v=>v.paused),true);else if(view.name==='desktop'){const btn=page.locator('.video-control');await page.waitForFunction(()=>!document.querySelector('video').paused);await btn.click();assert.equal(await page.locator('video').evaluate(v=>v.paused),true);await btn.click();await page.waitForFunction(()=>!document.querySelector('video').paused)}}
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1),false,item.id+' '+view.name);
   if(item.id==='cinematic-product'){const c=page.locator('canvas');await page.waitForFunction(()=>document.querySelector('canvas').dataset.frame!==undefined);if(view.name!=='reduced'){await page.evaluate(()=>window.scrollTo(0,document.querySelector('[data-stage]').offsetTop+innerHeight));await page.waitForTimeout(150);assert.ok(Number(await c.getAttribute('data-frame'))>0);await page.evaluate(()=>window.scrollTo(0,0));await page.waitForTimeout(150);assert.equal(await c.getAttribute('data-frame'),'0')}else assert.ok(await page.locator('.static-story').isVisible())}
   if(item.id==='layered-storytelling'){if(view.name==='desktop'){await page.evaluate(()=>{const e=document.querySelector('[data-reel-stage]');window.scrollTo(0,e.offsetTop+innerHeight*.7)});await page.waitForTimeout(150);assert.ok(Number(await page.locator('[data-reel-stage]').getAttribute('data-progress'))>0)}else if(view.name==='reduced')assert.ok(await page.locator('.static-story').isVisible())}
   if(item.id==='hardware-launch'){await page.getByRole('button',{name:'02 / Space'}).click();assert.match(await page.locator('[data-feature-detail]').textContent(),/wider soundstage/)}
   if(item.id==='elastic-interaction'||item.id==='shader-contact'){const wrap=page.locator('[data-renderer]');await wrap.scrollIntoViewIfNeeded();await page.waitForFunction(()=>document.querySelector('[data-renderer]').dataset.renderer!=='pending');assert.equal(await wrap.getAttribute('data-renderer'),'webgl2',item.id+' '+view.name);if(item.id==='elastic-interaction'){const c=page.locator('canvas');await c.focus();await c.press('ArrowRight');await page.waitForFunction(()=>Number(document.querySelector('canvas').dataset.drag.split(',')[0])>.05);await c.press('Escape');await page.waitForFunction(()=>Math.abs(Number(document.querySelector('canvas').dataset.drag.split(',')[0]))<.025);await page.getByRole('button',{name:'Cool'}).click();await page.waitForFunction(()=>document.querySelector('canvas').dataset.variant==='1')}}
   await page.screenshot({path:join(out,item.id+'-'+view.name+'.png')});
   await page.evaluate(()=>window.scrollTo(0,document.documentElement.scrollHeight));await page.waitForTimeout(100);assert.ok(await page.locator('footer').isVisible());assert.deepEqual(errors,[],item.id);assert.deepEqual(failed.filter(x=>!x.endsWith('/favicon.ico')),[],item.id);await page.close();
  }
 }
 const fallback=await browser.newPage();await fallback.addInitScript(()=>{const original=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(kind,...args){return kind==='webgl2'?null:original.call(this,kind,...args)}});
 await fallback.goto(origin+'/elastic-interaction/');await fallback.waitForFunction(()=>document.querySelector('[data-renderer]').dataset.renderer==='fallback');assert.ok(await fallback.locator('.fallback-art').isVisible());await fallback.close();
 await promisify(execFile)(process.execPath,['scripts/audit_scroll_performance.mjs',origin+'/cinematic-product/',join(out,'performance.json')],{timeout:60000});
 const perf=JSON.parse(readFileSync(join(out,'performance.json'),'utf8'));assert.ok(perf.samples>0);assert.equal(perf.status,'CAPTURED_FOR_REVIEW');assert.equal(perf.overflow,false);
 console.log('Nine creative studies exercised on desktop/mobile/reduced motion; synthetic evidence only.');
}finally{await browser.close();server.close()}
