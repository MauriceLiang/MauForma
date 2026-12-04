import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {auditPageComposition} from '../verification/tools/audit_page_composition.mjs';
const browser=await chromium.launch({headless:true});
try{
 for(const width of [1280,820,390])for(const font of [100,200]){
  const page=await browser.newPage({viewport:{width,height:850}});
  await page.setContent('<style>*{box-sizing:border-box}body{margin:0;font:1rem system-ui}header{padding:0 35px}nav{background:#ddd;border-radius:40px;height:50px}main{margin:0 20px}.heading{margin:12px 12px 0}.tabs{margin:12px 0}section{margin-top:12px}.split{display:grid;grid-template-columns:3fr 2fr;gap:12px}.panel{background:#eee;border-radius:16px;padding:12px;min-height:400px}.panel p{margin:0}.tool{display:flex;align-items:center;gap:8px}button{font:inherit;border:1px solid #bbb;border-radius:999px;height:56px;background:#ddd;padding:0 12px}.badge{display:inline-block;background:#ddd;border-radius:999px;padding:2px 10px}.fixed header{padding:0 20px}.fixed nav,.fixed button,.fixed .badge{border-radius:6px}.fixed .heading{margin-left:0;margin-right:0}.fixed .panel{min-height:0}.fixed .split{align-items:start}.fixed button{height:auto;min-height:2rem;padding:4px 16px}@media(max-width:500px){.split{grid-template-columns:1fr}header{padding:0 25px}}</style><header><nav aria-label="Global"><a aria-current="page">Library</a></nav></header><main><h1 class="heading">Library</h1><section class="tabs" role="tablist"><button role="tab">Items</button><button role="tab">Topics</button></section><section class="split"><article class="panel"><div class="tool"><button id="apply">Go</button><button>Find</button></div><p>Item name</p><span class="badge">Category</span><p id="identifier">object.internal_key</p></article><aside class="panel" id="detail"><h2>Details</h2><p>Short description</p></aside></section></main>');
  await page.evaluate(n=>document.documentElement.style.fontSize=n+'%',font);
  const bad=await auditPageComposition(page);
  const codes=new Set(bad.candidates.map(c=>c.code));
  if(font===100)assert.ok(codes.has('ACTION_PROPORTION_REVIEW'),JSON.stringify(bad));
  for(const code of ['CROSS_ROLE_PILL_SATURATION_REVIEW','PAGE_REGION_EDGE_DRIFT_REVIEW','REPEATED_TITLE_ROLE_REVIEW','INTERNAL_IDENTIFIER_AUDIENCE_REVIEW'])assert.ok(codes.has(code),code+JSON.stringify(bad));
  if(width>=820)assert.ok(codes.has('STRETCHED_PEER_SURFACE_REVIEW'),JSON.stringify(bad));
  await page.evaluate(()=>{document.body.classList.add('fixed');document.querySelector('#identifier').remove();document.querySelector('h1').textContent='Browse library';});
  const good=await auditPageComposition(page);
  assert.ok(!good.candidates.some(c=>['ACTION_PROPORTION_REVIEW','CROSS_ROLE_PILL_SATURATION_REVIEW','PAGE_REGION_EDGE_DRIFT_REVIEW','STRETCHED_PEER_SURFACE_REVIEW','REPEATED_TITLE_ROLE_REVIEW','INTERNAL_IDENTIFIER_AUDIENCE_REVIEW'].includes(c.code)),JSON.stringify(good));
  assert.equal(good.verification,'NOT_VERIFIED');
  await page.close();
 }
 console.log('Whole-page composition regression PASS: 3 widths and 2 text scales');
}finally{await browser.close()}
