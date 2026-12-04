import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {auditSurfaceEdges} from '../verification/tools/audit_surface_edges.mjs';
const browser=await chromium.launch({headless:true});
try{
 for(const width of [1280,390])for(const font of [100,200]){
  const page=await browser.newPage({viewport:{width,height:800}});
  await page.setContent('<style>*{box-sizing:border-box}main{padding:12px}.row{position:relative;margin:18px 0;padding-left:12px}.surface{position:relative;display:block;width:100%;min-height:60px;border:1px solid #456aff;border-radius:14px;background:#202c46;color:white;padding:12px;text-align:start}.border[aria-pressed=true]{border-inline-start:7px solid #456aff}.pseudo::after{content:"";position:absolute;right:0;top:0;bottom:0;width:6px;background:blue}.shadow{box-shadow:inset -5px 0 0 blue}.child span,.rail{position:absolute;left:0;top:5px;width:5px;height:40px;background:blue}.touch .rail{left:8px}.external .rail{left:0}.gradient{background:linear-gradient(90deg,blue 5px,#202c46 5px)}.good:focus{outline:3px solid blue}.fixed .border[aria-pressed=true]{border-inline-start-width:1px}.fixed .pseudo::after,.fixed .child span,.fixed .touch .rail{display:none}.fixed .shadow{box-shadow:none}.fixed .gradient{background:#202c46}</style><main><div class="row"><button id="border" class="surface border" aria-pressed="false">Selected action</button></div><div class="row"><div id="pseudo" class="surface pseudo">Details</div></div><div class="row"><div id="shadow" class="surface shadow">Summary</div></div><div class="row"><div id="child" class="surface child"><span></span>Details</div></div><div class="row touch"><i class="rail"></i><div id="touch" class="surface">Details</div></div><div class="row external"><i class="rail"></i><div id="external" class="surface">External mark</div></div><div class="row"><div id="gradient" class="surface gradient">Gradient</div></div><div class="row"><button id="good" class="surface good">Focus</button></div></main>');
  await page.evaluate(n=>document.documentElement.style.fontSize=n+'%',font);
  await page.locator('#border').evaluate(e=>e.setAttribute('aria-pressed','true'));
  await page.locator('#good').focus();
  const bad=await auditSurfaceEdges(page,{selector:'main'});
  for(const [surface,code] of [['#border','S0_ATTACHED_BORDER'],['#pseudo','S0_PSEUDO_STRIPE'],['#shadow','S0_INSET_STRIPE'],['#child','S0_TOUCHING_STRIP'],['#touch','S0_TOUCHING_STRIP'],['#gradient','S0_GRADIENT_EDGE_REVIEW']])
   assert.ok(bad.issues.some(x=>x.surface===surface&&x.code===code),JSON.stringify(bad));
  assert.equal(bad.passed,false);
  assert.ok(!bad.issues.some(x=>['#external','#good'].includes(x.surface)),JSON.stringify(bad));
  await page.locator('main').evaluate(e=>e.classList.add('fixed'));
  const good=await auditSurfaceEdges(page,{selector:'main'});
  assert.equal(good.passed,true,JSON.stringify(good));
  assert.equal(good.issues.length,0,JSON.stringify(good));
  await page.close();
 }
 console.log('S0 synthetic rendered regression PASS');
}finally{await browser.close()}
