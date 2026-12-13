import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { createServer } from 'node:http';
import { readFileSync, writeFileSync, mkdirSync, existsSync, statSync } from 'node:fs';
import { resolve, extname, sep, join } from 'node:path';
import { spawnSync, execFile } from 'node:child_process';
import { promisify } from 'node:util';
const root=resolve('laboratory/examples/creative-scenes');
const gen=spawnSync(process.execPath,['verification/tools/generate_creative_media.mjs'],{encoding:'utf8',timeout:60000});
assert.equal(gen.status,0,gen.stdout+'\n'+gen.stderr);
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.webm':'video/webm'};
const server=createServer((req,res)=>{let path=resolve(root,'.'+new URL(req.url,'http://localhost').pathname);if(!path.startsWith(root+sep))return res.writeHead(403).end();if(existsSync(path)&&statSync(path).isDirectory())path=join(path,'index.html');if(!existsSync(path))return res.writeHead(404).end();res.writeHead(200,{'Content-Type':mime[extname(path)]||'application/octet-stream'});res.end(readFileSync(path))});
await new Promise(ok=>server.listen(0,'127.0.0.1',ok));const origin='http://127.0.0.1:'+server.address().port;
const catalog=JSON.parse(readFileSync('resources/data/creative-scene-catalog.json','utf8')).cases;
const out=resolve('creative-scene-browser-artifacts');mkdirSync(out,{recursive:true});
const outcomes=[];
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
 for(const item of catalog){
  for(const view of [{name:'desktop',width:1440,height:900},{name:'mobile',width:390,height:844},{name:'reduced',width:390,height:844,reducedMotion:'reduce'}]){
   const page=await browser.newPage({viewport:{width:view.width,height:view.height},reducedMotion:view.reducedMotion||'no-preference'});
   page.setDefaultTimeout(8000);
   const errors=[];page.on('pageerror',e=>errors.push(String(e)));const failed=[];page.on('response',r=>{if(r.status()>=400)failed.push(r.url())});
   try {
   await page.goto(origin+'/'+item.id+'/',{waitUntil:'load'});
   assert.ok(await page.locator('h1,h2').first().isVisible(),item.id);
   await page.waitForTimeout(100);
   if(item.requires_video){await page.locator('video').evaluate(v=>v.readyState>=2?Promise.resolve():new Promise((ok,no)=>{v.addEventListener('canplay',ok,{once:true});setTimeout(()=>no(Error('video not playable')),5000)}));if(view.name==='reduced')assert.equal(await page.locator('video').evaluate(v=>v.paused),true);else if(view.name==='desktop'){const btn=page.locator('.video-control');await page.waitForFunction(()=>!document.querySelector('video').paused);await btn.click();assert.equal(await page.locator('video').evaluate(v=>v.paused),true);await btn.click();await page.waitForFunction(()=>!document.querySelector('video').paused)}}
   const overflow=await page.evaluate(()=>{
     const root=document.documentElement,w=root.clientWidth;
     return {width:w,scrollWidth:root.scrollWidth,offenders:[...document.querySelectorAll('body *')].map(e=>({tag:e.tagName,cls:typeof e.className==='string'?e.className:'',rect:e.getBoundingClientRect()})).filter(o=>o.rect.right>w+1||o.rect.left< -1).slice(0,20).map(o=>({tag:o.tag,cls:o.cls,left:Math.round(o.rect.left),right:Math.round(o.rect.right),width:Math.round(o.rect.width)}))};
   });
   assert.ok(overflow.scrollWidth<=overflow.width+1,item.id+' '+view.name+' overflow '+JSON.stringify(overflow));
   if (item.id === 'cinematic-product') {
    const canvas = page.locator('canvas');
    await page.waitForFunction(() => document.querySelector('canvas').dataset.frame === '0');
    if (view.name === 'reduced') {
     assert.ok(await page.locator('.static-story').isVisible());
    } else {
     await page.locator('[data-stage]').evaluate((stage) => {
      window.scrollTo(0, scrollY + stage.getBoundingClientRect().top + innerHeight);
     });
     await page.waitForFunction(() => Number(document.querySelector('canvas').dataset.frame) > 0);
     assert.ok(Number(await canvas.getAttribute('data-frame')) > 0);
     await page.evaluate(() => window.scrollTo(0, 0));
     await page.waitForFunction(() => scrollY === 0 && document.querySelector('canvas').dataset.frame === '0');
     assert.equal(await canvas.getAttribute('data-frame'), '0');
    }
   }
   if (item.id === 'layered-storytelling') {
    if (view.name === 'desktop') {
     const reel = page.locator('[data-reel-stage]');
     await reel.evaluate((stage) => {
      window.scrollTo(0, scrollY + stage.getBoundingClientRect().top + innerHeight * .7);
     });
     await page.waitForFunction(() => Number(document.querySelector('[data-reel-stage]').dataset.progress) > 0);
     assert.ok(Number(await reel.getAttribute('data-progress')) > 0);
    } else if (view.name === 'reduced') {
     assert.ok(await page.locator('.static-story').isVisible());
    }
   }
   if(item.id==='hardware-launch'){await page.getByRole('button',{name:'02 / Space'}).click();assert.match(await page.locator('[data-feature-detail]').textContent(),/wider soundstage/)}
   if(item.id==='elastic-interaction'||item.id==='shader-contact'){const wrap=page.locator('[data-renderer]');await wrap.scrollIntoViewIfNeeded();await page.waitForFunction(()=>document.querySelector('[data-renderer]').dataset.renderer!=='pending');assert.equal(await wrap.getAttribute('data-renderer'),'webgl2',item.id+' '+view.name);if(item.id==='elastic-interaction'){const c=page.locator('canvas');await c.focus();await c.press('ArrowRight');await page.waitForFunction(()=>Number(document.querySelector('canvas').dataset.drag.split(',')[0])>.05);await c.press('Escape');await page.waitForFunction(()=>Math.abs(Number(document.querySelector('canvas').dataset.drag.split(',')[0]))<.025);await page.getByRole('button',{name:'Cool'}).click();await page.waitForFunction(()=>document.querySelector('canvas').dataset.variant==='1')}}
   await page.screenshot({path:join(out,item.id+'-'+view.name+'.png')});
   await page.evaluate(()=>window.scrollTo(0,document.documentElement.scrollHeight));await page.waitForTimeout(100);assert.ok(await page.locator('footer').isVisible());
   assert.ok(await page.evaluate(()=>document.querySelector('footer').getBoundingClientRect().bottom<=innerHeight+2),'Footer not reached');
   assert.deepEqual(errors,[],item.id);assert.deepEqual(failed.filter(x=>!x.endsWith('/favicon.ico')),[],item.id);
   outcomes.push({scene:item.id,view:view.name,status:'PASS'});
   console.log('PASS',item.id,view.name);
   } catch(e) {
     const error=String(e.stack||e);outcomes.push({scene:item.id,view:view.name,status:'FAIL',error});
     console.error('FAIL',item.id,view.name,error);
     await page.screenshot({path:join(out,item.id+'-'+view.name+'-failed.png'),timeout:5000}).catch(()=>{});
   } finally {await page.close()}
  }
 }
 try {
 const fallback=await browser.newPage();fallback.setDefaultTimeout(8000);await fallback.addInitScript(()=>{const original=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(kind,...args){return kind==='webgl2'?null:original.call(this,kind,...args)}});
 await fallback.goto(origin+'/elastic-interaction/');await fallback.waitForFunction(()=>document.querySelector('[data-renderer]').dataset.renderer==='fallback');assert.ok(await fallback.locator('.fallback-art').isVisible());await fallback.close();
 outcomes.push({scene:'webgl-fallback',status:'PASS'});
 } catch(e) {outcomes.push({scene:'webgl-fallback',status:'FAIL',error:String(e.stack||e)});console.error(e)}
 try {
 await promisify(execFile)(process.execPath,['verification/tools/audit_scroll_performance.mjs',origin+'/cinematic-product/',join(out,'performance.json')],{timeout:60000});
 const perf=JSON.parse(readFileSync(join(out,'performance.json'),'utf8'));assert.ok(perf.samples>0);assert.equal(perf.status,'CAPTURED_FOR_REVIEW');assert.equal(perf.overflow,false);
 outcomes.push({scene:'performance',status:'PASS'});
 } catch(e) {outcomes.push({scene:'performance',status:'FAIL',error:String(e.stack||e)});console.error(e)}
 writeFileSync(join(out,'results.json'),JSON.stringify({status:'SYNTHETIC_REFERENCE_TEST',outcomes},null,2)+'\n');
 const failures=outcomes.filter(x=>x.status==='FAIL');
 console.log('Creative study checks:',outcomes.length-failures.length,'/',outcomes.length,'passed; synthetic evidence only.');
 assert.equal(outcomes.length,catalog.length*3+2);
 assert.equal(failures.length,0,JSON.stringify(failures,null,2));
}finally{await browser.close();server.close()}
