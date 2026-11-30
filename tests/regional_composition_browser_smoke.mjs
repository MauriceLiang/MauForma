import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {auditRegionalComposition} from '../scripts/audit_regional_composition.mjs';
import {auditPageComposition} from '../scripts/audit_page_composition.mjs';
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
 console.log('Regional composition regression PASS');
}finally{await browser.close()}
