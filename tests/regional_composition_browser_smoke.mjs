import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {auditRegionalComposition} from '../verification/tools/audit_regional_composition.mjs';
import {auditPageComposition} from '../verification/tools/audit_page_composition.mjs';
const browser=await chromium.launch({headless:true});
try{
 for(const width of [1280,390])for(const font of [100,200]){
  const page=await browser.newPage({viewport:{width,height:900}});
  await page.setContent('<style>body{margin:0;font:1rem system-ui}*{box-sizing:border-box}aside{width:min(440px,100%);padding:12px;border:1px solid gray}h2{font-size:1.6rem;margin:0 0 12px}h3{font-size:1.1rem;margin:0}.subject{border:1px solid gray;padding:12px;border-radius:12px}.rel{border-bottom:1px solid gray;padding:8px}.rule{position:relative;padding-top:8px}.rule::before{content:"";position:absolute;top:0;left:0;width:100%;height:1px;background:gray}.jump{display:inline-flex;align-items:center;height:40px;border:1px solid gray;border-radius:999px;padding:0 12px}.fixed .subject,.fixed .rel{border:0}.fixed .rule::before{display:none}.fixed hr{display:none}.fixed .jump{border-radius:6px}.fixed h2{font-size:1.1rem}</style><main><aside id="panel"><h2 id="generic">Object details</h2><div class="subject" id="subject"><h3 id="name">Object Alpha</h3><p>Actual description</p></div><hr><div id="rows"><div class="rel"><span>Related to</span><strong>Item one</strong></div><div class="rel"><span>Related to</span><strong>Item two</strong></div></div><div class="rule" id="rule">Scope note</div><a id="jump" class="jump" href="#detail">Open detail</a><details><summary id="disclosure">Sources</summary><p>Source A</p></details><div class="graph-legend" id="legend">Chart key</div></aside></main>');
  await page.evaluate(n=>document.documentElement.style.fontSize=n+'%',font);
  const has=(r,c)=>r.candidates.some(x=>x.code===c);
  const bad=await auditRegionalComposition(page);
  for(const c of ['LOCAL_SEPARATOR_SATURATION_REVIEW','LOCAL_NESTED_FRAME_REVIEW','LOCAL_SUBJECT_HIERARCHY_REVIEW','LOCAL_REPEATED_FIELD_REVIEW','LOCAL_INFORMATION_OWNER_REVIEW','LOCAL_DISCLOSURE_REVIEW','LOCAL_LINK_SHAPE_REVIEW'])assert.ok(has(bad,c),c+JSON.stringify(bad));
  assert.ok(has(await auditPageComposition(page),'LOCAL_SEPARATOR_SATURATION_REVIEW'));
  const scoped=await auditRegionalComposition(page,{selector:'#panel'});assert.ok(has(scoped,'LOCAL_NESTED_FRAME_REVIEW'));
  await page.evaluate(()=>{document.body.classList.add('fixed');document.querySelector('#generic').remove();const rows=document.querySelector('#rows');rows.innerHTML='<p>Related to:</p><ul><li>Item one</li><li>Item two</li></ul>';document.querySelector('main').append(document.querySelector('#legend'));});
  const after=await auditRegionalComposition(page);
  for(const c of ['LOCAL_SEPARATOR_SATURATION_REVIEW','LOCAL_NESTED_FRAME_REVIEW','LOCAL_SUBJECT_HIERARCHY_REVIEW','LOCAL_REPEATED_FIELD_REVIEW','LOCAL_LINK_SHAPE_REVIEW'])assert.ok(!has(after,c),c+JSON.stringify(after));
  assert.ok(has(after,'LOCAL_DISCLOSURE_REVIEW')); // legitimate native disclosure still reviewed
  await page.locator('#disclosure').focus();await page.locator('#disclosure').press('Enter');
  assert.ok(await page.locator('details').evaluate(e=>e.open));
  await page.close();
 }
 const page=await browser.newPage();
 await page.setContent('<main><table><tbody>'+Array.from({length:12},(_,i)=>'<tr style="border-bottom:1px solid gray"><td>Record '+i+'</td></tr>').join('')+'</tbody></table><fieldset><legend>Settings</legend><input></fieldset></main>');
 const valid=await auditRegionalComposition(page);
 assert.ok(!valid.candidates.some(x=>x.code==='LOCAL_SEPARATOR_SATURATION_REVIEW'),JSON.stringify(valid));
 await page.setContent('<main><aside style="width:300px"><div class="row" style="height:30px;margin-bottom:4px">One</div><div class="row" style="height:30px;margin-bottom:32px">Two</div><div class="row" style="height:30px">Three</div><div style="border-bottom:1px solid gray">Group A</div><div style="border-top:1px solid gray">Group B</div></aside></main>');
 const rhythm=await auditRegionalComposition(page);
 assert.ok(rhythm.candidates.some(x=>x.code==='LOCAL_PEER_RHYTHM_REVIEW'),JSON.stringify(rhythm));
 assert.ok(rhythm.candidates.some(x=>x.code==='LOCAL_REDUNDANT_BOUNDARY_REVIEW'),JSON.stringify(rhythm));
 // Identical engineering components may render with or without visible shells.
 for(const width of [1280,390]){
  await page.setViewportSize({width,height:900});
  await page.setContent('<style>*{box-sizing:border-box}body{margin:0;font:16px system-ui}main{padding:16px}#records,#gallery,#metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-bottom:24px}#records article{border:1px solid #bbb;padding:12px;border-radius:8px}#gallery a{display:block;background:#eee;padding:12px;border-radius:6px;color:#111}#metrics li{list-style:none;box-shadow:0 0 0 1px #ccc;padding:12px}#records.flat{display:block}#records.flat article{border:0;border-radius:0;padding:8px 0}#gallery a img{display:block;width:100%;height:60px}ul{padding:0}@media(max-width:500px){#records,#gallery,#metrics{grid-template-columns:1fr}}</style><main><section id="records">'+[1,2,3,4].map(i=>'<article><strong>Record '+i+'</strong><p>Updated today</p></article>').join('')+'</section><section id="gallery">'+[1,2,3].map(i=>'<a href="#preview'+i+'"><img alt="" src="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%2260%22 height=%2260%22/%3E">Preview '+i+'</a>').join('')+'</section><ul id="metrics">'+[1,2,3].map(i=>'<li>Metric '+i+'<br>42</li>').join('')+'</ul></main>');
  const candidatesFor=(r,id)=>r.candidates.find(c=>c.code==='LOCAL_CARD_COLLECTION_REVIEW'&&c.paths.includes(id));
  const before=await auditRegionalComposition(page);
  assert.equal(candidatesFor(before,'#records')?.metrics.cardCount,4,JSON.stringify(before));
  assert.equal(candidatesFor(before,'#gallery')?.metrics.mediaCount,3,JSON.stringify(before));
  assert.equal(candidatesFor(before,'#gallery')?.metrics.interactiveCount,3,JSON.stringify(before));
  assert.equal(candidatesFor(before,'#metrics')?.metrics.cardCount,3,JSON.stringify(before));
  assert.equal(before.coverage.cardCollections,3,JSON.stringify(before));
  assert.ok(candidatesFor(await auditPageComposition(page),'#records'));
  await page.locator('#records').evaluate(e=>e.classList.add('flat'));
  const after=await auditRegionalComposition(page);
  assert.ok(!candidatesFor(after,'#records'),JSON.stringify(after));
  assert.ok(candidatesFor(after,'#gallery'),JSON.stringify(after)); // candidate, not a prohibition
  assert.equal(after.coverage.cardCollections,2,JSON.stringify(after));
  assert.equal(await page.locator('#records article').count(),4);
  assert.equal(await page.locator('#gallery a').count(),3);
 }
 await page.setViewportSize({width:900,height:700});
 await page.setContent('<style>*{box-sizing:border-box}#outer{width:300px;height:200px;padding:11px;border:1px solid #777;border-radius:28px}#inner{width:100%;height:100%;border:1px solid #777;border-radius:28px}#marks{display:flex;gap:8px}.badge{display:inline-block;background:#ddd;padding:4px 8px;border-radius:14px}#material{width:220px;height:80px;background:rgba(40,60,80,.4);backdrop-filter:blur(8px)}#gradient{width:220px;height:80px;background:linear-gradient(90deg,#124,#78a)}</style><main><section id="outer"><section id="inner">Nested object</section></section><section id="marks">'+[1,2,3,4].map(i=>'<span class="badge">Label '+i+'</span>').join('')+'</section><div id="material">Frosted surface</div><div id="gradient">Gradient surface</div></main>');
 const visual=await auditRegionalComposition(page);
 const has=(r,c)=>r.candidates.some(x=>x.code===c);
 assert.ok(has(visual,'LOCAL_INSET_SHAPE_REVIEW'),JSON.stringify(visual));
 assert.ok(has(visual,'LOCAL_AUXILIARY_EMPHASIS_REVIEW'),JSON.stringify(visual));
 assert.ok(visual.coverage.material.gradientSurfaces>=1);
 assert.ok(visual.coverage.material.translucentSurfaces>=1);
 assert.ok(visual.coverage.material.backdropFilteredSurfaces>=1);
 await page.evaluate(()=>{document.querySelector('#inner').style.borderRadius='16px';document.querySelectorAll('.badge').forEach(e=>e.classList.remove('badge'));});
 const refined=await auditRegionalComposition(page);
 assert.ok(!has(refined,'LOCAL_INSET_SHAPE_REVIEW'),JSON.stringify(refined));
 assert.ok(!has(refined,'LOCAL_AUXILIARY_EMPHASIS_REVIEW'),JSON.stringify(refined));
 assert.deepEqual(refined.coverage.material,visual.coverage.material);
 // Synthetic composite workspace; verify both useful repetition and real editor behavior.
 for(const width of [900,390]){
  await page.setViewportSize({width,height:700});
  await page.setContent('<style>*{box-sizing:border-box}body{margin:0;font:16px system-ui}main{padding:12px}section,aside{padding:12px}#composer{width:100%;max-width:560px;border:1px solid #777;border-radius:12px;background:#eee;padding:12px}textarea{display:block;width:100%;min-height:56px;background:#fff;border:1px solid #777}#composer.unified textarea{background:transparent;border:0;resize:none}button{margin-top:8px}</style><main><section id="toolbar"><a id="overview" href="#sources">Sources</a><p id="globalNotice" role="status">Do not include private information.</p></section><section id="results"><a id="contextual" href="#sources">Inspect sources</a><a id="distinct" href="#other">Sources</a><div id="log" role="log" aria-label="Results"></div></section><aside id="sources">Source records</aside><section id="inputRegion"><p id="inputNotice" data-mf-required-notice>Do not include private information.</p><div id="composer"><form><label for="draft">Message</label><textarea id="draft"></textarea><button type="submit">Send</button></form></div></section><aside id="other">Other records</aside></main>');
  await page.evaluate(()=>{const f=document.querySelector('form'),t=document.querySelector('textarea');f.addEventListener('submit',e=>{e.preventDefault();if(!t.value.trim())return;const p=document.createElement('p');p.textContent=t.value;document.querySelector('#log').append(p);t.value='';});t.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();f.requestSubmit();}});t.addEventListener('input',()=>{if(document.querySelector('#composer').classList.contains('unified')){t.style.height='auto';t.style.height=Math.min(160,t.scrollHeight)+'px';}});});
  const initial=await auditRegionalComposition(page);
  for(const c of ['LOCAL_COMPOSITE_EDITOR_REVIEW','CROSS_REGION_ACTION_TARGET_REVIEW','CROSS_REGION_NOTICE_TIMING_REVIEW'])assert.ok(has(initial,c),c+JSON.stringify(initial));
  const shared=initial.candidates.find(c=>c.code==='CROSS_REGION_ACTION_TARGET_REVIEW');
  assert.ok(shared.paths.includes('#overview')&&shared.paths.includes('#contextual')&&!shared.paths.includes('#distinct'));
  assert.ok(has(await auditPageComposition(page),'LOCAL_COMPOSITE_EDITOR_REVIEW'));
  await page.locator('#composer').evaluate(e=>e.classList.add('unified'));
  const result=await auditRegionalComposition(page);
  assert.ok(!has(result,'LOCAL_COMPOSITE_EDITOR_REVIEW'),JSON.stringify(result));
  assert.ok(has(result,'CROSS_REGION_ACTION_TARGET_REVIEW'));
  assert.ok(has(result,'CROSS_REGION_NOTICE_TIMING_REVIEW'));
  const draft=page.locator('#draft');
  await draft.fill('Example line');
  await draft.press('Shift+Enter');
  await draft.pressSequentially('second line');
  assert.equal(await draft.inputValue(),'Example line\nsecond line');
  await draft.evaluate(e=>e.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',isComposing:true,bubbles:true,cancelable:true})));
  assert.equal(await page.locator('#log p').count(),0);
  await draft.press('Enter');
  assert.equal(await page.locator('#log p').count(),1);
  assert.equal(await draft.inputValue(),'');
  assert.equal(await page.locator('#inputNotice').isVisible(),true);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 }
 // Content-driven design: two large surfaces in different transparent wrappers.
 // Same data/controls, two real structures; retained account card is legitimate.
 for(const width of [1100,390]){
  const page=await browser.newPage({viewport:{width,height:850}});
  await page.setContent(`<style>*{box-sizing:border-box}body{margin:0;font:16px system-ui;background:#fff}main{padding:16px;min-height:750px}.grid{display:grid;grid-template-columns:2fr 1fr;gap:16px}.surface{padding:20px;border:1px solid #999;border-radius:14px;background:#eee;min-height:230px}.cost{min-height:200px;background:linear-gradient(100deg,#ddd,#eee)}h2{margin:0 0 16px}p{margin:10px 0}#activity{margin-top:16px}.open #quota,.open #cost,.open #activity{border:0;background:none;border-radius:0;padding:0;min-height:0}.open #quota strong{font-size:40px}.open #activity{margin-top:30px}@media(max-width:600px){.grid{grid-template-columns:1fr}}</style><main id="dashboard"><div class="grid"><div><section id="quota" class="surface"><h2>Quota</h2><strong>97%</strong><p>6 days until reset</p><p>16.9M / 2.6B / 14.3B tokens</p></section></div><div><section id="account" class="surface"><h2>Account</h2><p>Pro 5x</p><button id="switch">Switch account</button><p id="status" role="status">Current account</p></section></div></div><div><section id="cost" class="surface cost"><h2>Estimated cost</h2><p>US$1,300.68 — estimate, not a bill</p></section></div><div><section id="activity" class="surface"><h2>Activity</h2><p>Daily and weekly totals</p></section></div></main>`);
  await page.locator('#switch').evaluate(e=>e.addEventListener('click',()=>document.querySelector('#status').textContent='Account switched'));
  const initial=await auditRegionalComposition(page,{selector:'#dashboard'});
  const code='CONTENT_SURFACE_DOMINANCE_REVIEW';
  assert.ok(initial.candidates.some(x=>x.code===code&&x.paths.includes('#quota')),JSON.stringify(initial));
  assert.ok(initial.candidates.some(x=>x.code===code&&x.paths.includes('#cost')),JSON.stringify(initial));
  assert.equal(initial.coverage.cardCollections,0);
  const originalText=await page.locator('#dashboard').innerText();
  await page.locator('#dashboard').evaluate(e=>e.classList.add('open'));
  const revised=await auditRegionalComposition(page,{selector:'#dashboard'});
  assert.equal(revised.coverage.contentSurfaces.outerShellCount,1,JSON.stringify(revised));
  assert.ok(revised.coverage.contentSurfaces.scopeCoverage<initial.coverage.contentSurfaces.scopeCoverage);
  assert.ok(!revised.candidates.some(x=>x.code===code&&x.paths.includes('#quota')));
  assert.ok(!revised.candidates.some(x=>x.code===code&&x.paths.includes('#cost')));
  assert.equal(await page.locator('#dashboard').innerText(),originalText);
  assert.ok(await page.locator('#account').evaluate(e=>getComputedStyle(e).borderTopWidth==='1px'));
  await page.locator('#switch').click();
  assert.equal(await page.locator('#status').innerText(),'Account switched');
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.close();
 }
 // Two dispersed panels and a single enclosing shell also require review.
 {
  const page=await browser.newPage({viewport:{width:1000,height:800}});
  await page.setContent('<style>*{box-sizing:border-box}body{margin:0}main{min-height:800px;padding:20px}section{padding:20px;height:340px;margin-bottom:12px;border-radius:16px}#first{background:linear-gradient(#eee,#ddd)}#second{background:#eee}#mega{height:720px;border:1px solid #888}.inner{height:180px;background:#ddd;padding:12px}</style><main id="scope"><div><section id="first"><h2>Usage</h2><p>97%</p></section></div><div><section id="second"><h2>Activity</h2><p>Daily tokens</p></section></div></main>');
  let result=await auditRegionalComposition(page,{selector:'#scope'});
  const dominant=r=>r.candidates.filter(x=>x.code==='CONTENT_SURFACE_DOMINANCE_REVIEW');
  assert.equal(result.coverage.contentSurfaces.outerShellCount,2,JSON.stringify(result));
  assert.equal(result.coverage.cardCollections,0);
  assert.equal(dominant(result).length,2,JSON.stringify(result));
  await page.locator('#scope').evaluate(e=>e.innerHTML='<section id="mega"><h2>Usage</h2><div class="inner"><h3>Activity</h3><p>Daily tokens</p></div><h3>Cost</h3><p>Estimate, not a bill</p></section>');
  result=await auditRegionalComposition(page,{selector:'#scope'});
  assert.equal(result.coverage.contentSurfaces.outerShellCount,1);
  assert.equal(result.coverage.contentSurfaces.maxDepth,2);
  assert.ok(result.coverage.contentSurfaces.scopeCoverage<=1);
  assert.ok(dominant(result).some(x=>x.paths.includes('#mega')),JSON.stringify(result));
  await page.close();
 }
 console.log('Regional composition and integrated experience regression PASS');
}finally{await browser.close()}
