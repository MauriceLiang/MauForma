import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {auditFormControls} from '../verification/tools/audit_form_controls.mjs';
const browser=await chromium.launch();
try{
  const page=await browser.newPage({viewport:{width:1280,height:920}, reducedMotion:'no-preference'});
  const open=file=>page.goto(new URL('../laboratory/examples/press/'+file+'.html',import.meta.url).href);
  const errors=[];
  page.on('pageerror',error=>errors.push(error.message));
  await open('queue');
  // Sample a real running reorder at a known time, then interrupt it before paint.
  const sample=await page.evaluate(()=>{
    const position=()=>['#schedule','#jobs'].map((root,i)=>{
      const rect=document.querySelector(root+' [data-key=bloom]').getBoundingClientRect();
      return i?rect.y:rect.x;
    });
    const seek=millis=>{
      const active=document.getAnimations().filter(a=>a.effect.target.dataset.key);
      for(const a of active){a.pause();a.currentTime=millis}
      return active.length;
    };
    const initial=position();
    document.querySelector('[aria-label="提前花期"]').click();
    const count=seek(100),between=position();
    document.querySelector('[aria-label="推后花期"]').click();
    seek(0);
    const interrupted=position();
    document.getAnimations().forEach(a=>a.finish());
    return {initial,count,between,interrupted,final:position(),focus:document.activeElement.ariaLabel};
  });
  assert.equal(sample.count,4);
  for(let i=0;i<2;i++){
    assert.ok(sample.between[i]<sample.initial[i]-5,JSON.stringify(sample));
    assert.ok(Math.abs(sample.interrupted[i]-sample.between[i])<1,JSON.stringify(sample));
    assert.ok(Math.abs(sample.final[i]-sample.initial[i])<1);
  }
  assert.equal(sample.focus,'提前花期');
  await open('studio');
  const toggle=await page.evaluate(()=>{
    const control=document.querySelector('.rocker'), plate=document.querySelector('#proof g');
    getComputedStyle(plate).opacity;
    control.click();
    const animation=plate.getAnimations()[0];
    animation.pause();animation.currentTime=65;
    const opacity=Number(getComputedStyle(plate).opacity);
    control.click();
    const reverse=Number(getComputedStyle(plate).opacity);
    const input=document.querySelector('#shift');
    input.value=3;
    input.dispatchEvent(new Event('input'));
    return {opacity,reverse,retained:document.querySelector('#proof g')===plate,offset:plate.nextElementSibling.transform.baseVal[0].matrix.e};
  });
  assert.ok(toggle.opacity>0&&toggle.opacity<1);
  assert.ok(Math.abs(toggle.reverse-toggle.opacity)<.02);
  assert.ok(toggle.retained);
  assert.ok(Math.abs(toggle.offset-3*600/420)<.01);
  await open('gallery');
  await page.evaluate(()=>{
    document.querySelector('#size').click();
    document.getAnimations().forEach(a=>a.pause());
  });
  assert.ok(await page.evaluate(()=>document.getAnimations().length>0));
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(()=>!document.getAnimations().length);
  await page.locator('#year').click();
  assert.equal(await page.evaluate(()=>document.getAnimations().length),0);
  await page.setViewportSize({width:320,height:800});
  for(const name of ['studio','queue','gallery']){
    await open(name);
    const report=await auditFormControls(page);
    assert.ok(!report.candidates.some(c=>c.code==='PLATFORM_CONTROL_PAINT_REVIEW'||c.code==='NATIVE_POPUP_EVIDENCE_REQUIRED'));
    const overflow=await page.evaluate(()=>{
      document.documentElement.style.fontSize='200%';
      return [...document.querySelectorAll('body *:not(svg *)')].filter(el=>el.getBoundingClientRect().right>innerWidth+1)
        .map(el=>[el.localName,el.id,el.className,Math.round(el.getBoundingClientRect().right)]).slice(0,6);
    });
    assert.deepEqual(overflow,[],name+JSON.stringify(overflow));
  }
  assert.deepEqual(errors,[]);
  console.log('Press motion, reversal, linked layers, focus, reduced motion and enlarged text passed');
}finally{await browser.close()}
