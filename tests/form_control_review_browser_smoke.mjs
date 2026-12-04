import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {auditFormControls} from '../verification/tools/audit_form_controls.mjs';
const browser=await chromium.launch({headless:true});
try{
 for(const width of [1280,760,390])for(const font of [100,200]){
  const page=await browser.newPage({viewport:{width,height:760}});
  await page.setContent('<style>*{box-sizing:border-box}body{font:16px system-ui}form{display:flex;align-items:end;gap:12px;flex-wrap:wrap}label{display:block;font:inherit;margin-bottom:5px}.field{flex:1;min-width:130px}input,select,button{font:inherit;height:48px;border:1px solid gray;border-radius:8px;padding:4px 8px;width:100%}select{height:25px}.action{width:auto;border-radius:30px}.fixed .action,.fixed button[role=combobox]{border-radius:8px;height:48px}@media(max-width:500px){form{display:grid}.field{min-width:0}}</style><main><form><div class="field"><label for="query">Query</label><input id="query"></div><div class="field"><label for="kind">Kind</label><select id="kind"><option>All categories</option></select></div><button class="action" type="button">Apply</button></form></main>');
  await page.evaluate(n=>document.documentElement.style.fontSize=n+'%',font);
  const bad=await auditFormControls(page,{selector:'main'});
  assert.ok(bad.candidates.some(c=>c.code==='NATIVE_POPUP_EVIDENCE_REQUIRED'),JSON.stringify(bad));
  if(width>=760)for(const code of ['FORM_CONTROL_HEIGHT_DRIFT','FORM_CONTROL_ALIGNMENT_DRIFT','FORM_LABEL_ALIGNMENT_DRIFT','FORM_CONTROL_RADIUS_DRIFT'])assert.ok(bad.candidates.some(c=>c.code===code),code+JSON.stringify(bad));
  if(width===390)assert.ok(!bad.candidates.some(c=>c.code==='FORM_CONTROL_HEIGHT_DRIFT'),JSON.stringify(bad));
  await page.locator('form').evaluate(e=>{e.classList.add('fixed');const n=e.querySelector('select');const b=document.createElement('button');b.id=n.id;b.type='button';b.setAttribute('role','combobox');b.setAttribute('aria-expanded','false');b.setAttribute('aria-controls','opts');b.textContent='All categories';n.replaceWith(b);const pop=document.createElement('div');pop.id='opts';pop.setAttribute('role','listbox');pop.hidden=true;pop.innerHTML='<div role="option" aria-selected="true">All categories</div>';document.body.append(pop);b.addEventListener('click',()=>{b.setAttribute('aria-expanded','true');pop.hidden=false})});
  const good=await auditFormControls(page,{selector:'main'});
  assert.deepEqual(good.candidates,[],JSON.stringify(good));
  await page.locator('#kind').click();
  const open=await auditFormControls(page,{selector:'main'});
  assert.ok(!open.candidates.some(c=>c.code==='OPEN_SELECTION_POPUP_REVIEW'),JSON.stringify(open));
  await page.locator('#opts').evaluate(e=>e.hidden=true);
  const broken=await auditFormControls(page,{selector:'main'});
  assert.ok(broken.candidates.some(c=>c.code==='OPEN_SELECTION_POPUP_REVIEW'),JSON.stringify(broken));
  await page.close();
 }
 console.log('Form-control review synthetic regression PASS');
}finally{await browser.close()}
