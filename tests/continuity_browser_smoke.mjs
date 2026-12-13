import assert from 'node:assert/strict';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import {chromium} from 'playwright';
const root=path.resolve('.'),out=path.resolve(process.env.MAUFORMA_BROWSER_EVIDENCE || 'continuity-browser-artifacts');
fs.mkdirSync(out,{recursive:true});
const studyPath='/laboratory/examples/design-studies/continuity/';
const server=http.createServer((req,res)=>{const u=new URL(req.url,'http://localhost'),target=path.resolve(root,'.'+u.pathname);if(!target.startsWith(root+path.sep)||!(u.pathname.startsWith(studyPath)||u.pathname.startsWith('/resources/implementations/motion/'))){res.writeHead(403).end();return}const file=u.pathname.endsWith('/')?path.join(target,'index.html'):target;try{res.writeHead(200,{'Content-Type':/\.m?js$/.test(file)?'text/javascript':file.endsWith('.css')?'text/css':'text/html'});res.end(fs.readFileSync(file))}catch{res.writeHead(404).end()}});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH});
const evidence=[];
const base='http://127.0.0.1:'+server.address().port+studyPath;
const capture=async(page,name,width)=>page.screenshot({path:path.join(out,name+'-'+width+'.png'),fullPage:true,animations:'allow'});
const settled=page=>page.waitForFunction(()=>!document.querySelector('[data-geometry-moving]')&&!document.getAnimations().some(a=>a.playState==='running'||a.pending));
const rect=page=>page.locator('#subject').boundingBox();
const delta=(a,b)=>Math.max(...['x','y','width','height'].map(k=>Math.abs(a[k]-b[k])));
const velocityBetween = (from, to) => Object.fromEntries(['x', 'y', 'width', 'height'].map(axis => [
  axis, (to[axis] - from[axis]) * 1000 / (to.time - from.time),
]));
try{
 for(const width of [1280,390]){
  const context=await browser.newContext({viewport:{width,height:850},colorScheme:'light',reducedMotion:'no-preference'});
  const page=await context.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())});
  await page.goto(base+'#overview');await settled(page);
  await page.evaluate(()=>{window.__shell=document.querySelector('#shell');window.__subject=document.querySelector('#subject');window.__title=document.querySelector('#subject-title')});
  const start=await rect(page),header=await page.locator('#shell').boundingBox();
  await capture(page,'overview',width);
  // Capture before, during and after actual route transition; action happens in the same evaluation as sampling.
  const samples=await page.evaluate(async()=>{
   const node=document.querySelector('#subject'),r=()=>{const b=node.getBoundingClientRect();return {x:b.x,y:b.y,width:b.width,height:b.height}};
   const before=r();document.querySelector('#open-detail').click();const immediate=r(),frames=[];
   const started=performance.now();await new Promise(resolve=>{const tick=t=>{frames.push({time:t-started,...r()});if(t-started>=440)resolve();else requestAnimationFrame(tick)};requestAnimationFrame(tick)});
   return {before,immediate,frames};
  });
  assert.ok(delta(samples.before,samples.immediate)<5,'shared subject must start at visible origin');
  await settled(page);
  const end=await rect(page);assert.ok(delta(start,end)>20,'actual layout changes');
  assert.ok(samples.frames.some(r=>delta(r,start)>5&&delta(r,end)>5),'intermediate geometry sampled');
  assert.equal(new URL(page.url()).hash,'#detail');
  assert.equal(await page.locator('#subject-title').textContent(),'Field optic 07');
  assert.ok(await page.evaluate(()=>window.__shell===document.querySelector('#shell')&&window.__subject===document.querySelector('#subject')&&window.__title===document.querySelector('#subject-title')));
  assert.ok(delta(header,await page.locator('#shell').boundingBox())<1,'stable shell');
  assert.equal(await page.locator('nav [aria-current=page]').count(),1);
  assert.equal(await page.evaluate(()=>document.activeElement.id),'subject-title');
  await capture(page,'detail',width);
  // Real browser history and reverse focus restore.
  await page.goBack();await page.waitForURL('**/#overview');await settled(page);assert.ok(delta(start,await rect(page))<2);assert.equal(await page.evaluate(()=>document.activeElement.id),'open-detail');
  await page.goForward();await page.waitForURL('**/#detail');await settled(page);
  // Interrupt around early and late phases, retarget from current rendered rectangle.
  for(const wait of [110,265]){
    const result=await page.evaluate(async wait=>{
      const node=document.querySelector('#subject'),r=()=>{const b=node.getBoundingClientRect();return {x:b.x,y:b.y,width:b.width,height:b.height}};
      document.querySelector('nav [data-route="overview"]').click();
      await new Promise(resolve=>setTimeout(resolve,wait));
      const sample=()=>new Promise(resolve=>requestAnimationFrame(time=>resolve({time,...r()})));
      const first=await sample(), before=await sample();
      let retarget;
      node.addEventListener('mf-subject-retarget',event=>{retarget=event.detail},{once:true});
      document.querySelector('nav [data-route="detail"]').click();
      const after = {time: performance.now(), ...r()};
      const afterFrames = [await sample(), await sample(), await sample()];
      return {first,before,after,afterFrames,retarget};
    },wait);
    assert.ok(delta(result.before,result.after)<5,'interrupt retarget from visible geometry '+wait);
    const { inherited, appliedVelocity } = result.retarget;
    assert.deepEqual(appliedVelocity,inherited,'retarget preserved the painted spring velocity');
    const measuredVelocity = velocityBetween(result.first, result.before);
    const measuredVelocityAfter = velocityBetween(result.afterFrames[0], result.afterFrames[1]);
    assert.ok([...Object.values(measuredVelocity), ...Object.values(measuredVelocityAfter)].every(Number.isFinite));
    assert.ok(Object.values(inherited).some(v=>Math.abs(v)>4),'interrupt an actively moving subject');
    await settled(page);assert.ok(delta(end,await rect(page))<2,'latest route wins');
    evidence.push({width,interruptionMs:wait,retargetDelta:delta(result.before,result.after),measuredVelocity,
      measuredVelocityAfter,inherited,appliedVelocity, target:result.retarget.to,
      beforeFrames:[result.first,result.before], retargetSample:result.after, afterFrames:result.afterFrames});
  }
  // Immediate route intent across unrelated view, without a false media transform.
  await page.evaluate(()=>{document.querySelector('nav [data-route="overview"]').click();document.querySelector('nav [data-route="settings"]').click()});
  assert.equal(await page.locator('#work').isVisible(),false);
  assert.equal(await page.locator('#settings-panel').isVisible(),true);
  assert.equal(await page.locator('#subject').evaluate(n=>n.getAnimations().length),0);
  const readTheme = () => page.locator('html').getAttribute('data-theme');
  const waitForTheme = theme => page.waitForFunction(value => document.documentElement.dataset.theme === value, theme);
  await page.locator('#system-theme').focus();
  await page.emulateMedia({colorScheme:'dark'});
  await waitForTheme('dark');
  assert.equal(await page.evaluate(()=>document.activeElement.id),'system-theme');
  assert.equal(new URL(page.url()).hash,'#settings');
  await page.emulateMedia({colorScheme:'light'});
  await waitForTheme('light');
  await page.locator('#theme').click();assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');await capture(page,'settings-dark',width);
  assert.equal(await page.getByRole('button',{name:'Switch to light mode'}).count(),1);
  await page.emulateMedia({colorScheme:'dark'});
  await page.emulateMedia({colorScheme:'light'});
  assert.equal(await readTheme(),'dark','explicit dark preference survives system changes');
  await page.locator('#disable-motion').check();
  await page.locator('nav [data-route="overview"]').click();
  assert.equal(await page.locator('#subject').evaluate(n=>n.getAnimations().length),0);
  assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');
  await page.reload();assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');assert.equal(await page.locator('html').getAttribute('data-motion'),'off');
  await page.locator('nav [data-route="settings"]').click();
  await page.locator('#system-theme').click();
  await waitForTheme('light');
  await page.locator('#disable-motion').uncheck();
  await page.locator('nav [data-route="overview"]').click();
  await page.evaluate(()=>document.querySelector('nav [data-route="detail"]').click());
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(()=>document.documentElement.dataset.motion==='off');
  assert.equal(await page.locator('#subject').evaluate(n=>n.getAnimations().length),0);assert.ok(delta(end,await rect(page))<2);
  await page.emulateMedia({reducedMotion:'no-preference'});await page.waitForFunction(()=>document.documentElement.dataset.motion==='on');
  await page.evaluate(()=>document.querySelector('nav [data-route="overview"]').click());
  await page.setViewportSize({width:width===1280?1000:360,height:850});
  await settled(page);assert.equal(await page.locator('#subject').evaluate(n=>n.getAnimations().length),0);
  assert.equal(await page.locator('nav [aria-current=page]').count(),1);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'no horizontal overflow');
  await capture(page,'resized-settled',width);
  assert.deepEqual(errors,[]);
  evidence.push({width,routeStart:delta(samples.before,samples.immediate),samples:samples.frames.length,source:start,destination:end});
  await context.close();
 }
 // Deep-link without a source, and fallback without WAAPI.
 const ctx=await browser.newContext({viewport:{width:900,height:700}});
 await ctx.addInitScript(()=>{Element.prototype.animate=undefined});
 const page=await ctx.newPage();await page.goto(base+'#detail');
 assert.equal(await page.locator('#work').getAttribute('data-route'),'detail');
 assert.equal(await page.locator('html').getAttribute('data-motion'),'off');
 await page.locator('#return-overview').click();
 assert.equal(new URL(page.url()).hash,'#overview');
 await ctx.close();
 // Hold the app module back to inspect the scheme set by the document itself.
 const bootstrap = await browser.newContext({colorScheme:'dark'});
 const firstPage = await bootstrap.newPage();
 await firstPage.route('**/continuity/app.js', route => route.abort());
 await firstPage.goto(base);
 assert.equal(await firstPage.locator('html').getAttribute('data-theme'),'dark');
 await firstPage.evaluate(() => localStorage.setItem('mf-continuity-theme','light'));
 await firstPage.reload();
 assert.equal(await firstPage.locator('html').getAttribute('data-theme'),'light');
 await firstPage.evaluate(() => localStorage.setItem('mf-continuity-theme','obsolete-preference'));
 await firstPage.reload();
 assert.equal(await firstPage.locator('html').getAttribute('data-theme'),'dark');
 assert.equal(await firstPage.locator('html').evaluate(node => getComputedStyle(node).colorScheme),'dark');
 await firstPage.addInitScript(() => {
   Object.defineProperty(window,'localStorage',{get() { throw new DOMException('Storage unavailable','SecurityError'); }});
 });
 await firstPage.reload();
 assert.equal(await firstPage.locator('html').getAttribute('data-theme'),'dark');
 await bootstrap.close();
 const themeChecks = ['live-system', 'explicit-override', 'reload-persistence', 'restore-system', 'focus-and-route', 'before-app-saved-value', 'before-app-invalid-value', 'before-app-storage-unavailable'];
 fs.writeFileSync(path.join(out,'geometry.json'),JSON.stringify({status:'DEMO_ONLY',browser:browser.version(),evidence,themeChecks,limitations:['Velocity state checked at retarget; frame-derived velocity is a finite difference','Synthetic Chromium study']},null,2));
 console.log('Shared subject, persistent shell, history, retargeting, theme, reduced motion and fallback: PASS (DEMO ONLY)');
}finally{await browser.close();await new Promise(resolve=>server.close(resolve))}
