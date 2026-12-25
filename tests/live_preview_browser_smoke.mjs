import assert from 'node:assert/strict';
import {mkdir,writeFile} from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {chromium} from 'playwright';
import {auditLivePreview} from '../verification/tools/audit_live_preview.mjs';

// An optional checkout path replays exactly the same steps against an older revision.
const root=path.resolve(process.argv[2]||'.');
const dir=path.resolve(process.argv[3]||'live-preview-browser-artifacts');
await mkdir(dir,{recursive:true});
const browser=await chromium.launch();
try{
  const failures=[];
  const fixture=await browser.newPage();
  await fixture.setContent(`<button>Move</button><div style="height:40px;overflow:hidden">
    <div id="result" style="height:80px"></div></div>`);
  const sample=()=>auditLivePreview(fixture,{control:'button',result:'#result'});
  assert.equal((await sample()).regions.result.visibleFraction,.5);
  await fixture.locator('#result').evaluate(el=>el.style.opacity=0);
  assert.deepEqual((await sample()).candidates,[{code:'REGION_HIDDEN',role:'result'}]);
  await fixture.locator('#result').evaluate(el=>el.remove());
  assert.equal((await sample()).status,'NOT_AUDITED');
  await fixture.close();
  for(const [width,height,font] of [[1440,900,100],[390,844,100],[320,568,100],[320,900,200],[812,375,100]]){
    const page=await browser.newPage({viewport:{width,height},reducedMotion:'reduce'});
    await page.goto(pathToFileURL(path.join(root,'laboratory/examples/press/studio.html')).href);
    await page.evaluate(n=>document.documentElement.style.fontSize=n+'%',font);
    await page.evaluate(()=>document.fonts.ready);
    const capture=async(state,control)=>{
      const file=path.join(dir,width+'-'+height+'-'+font+'-'+state);
      const sample=await auditLivePreview(page,{control,result:'#proof svg'});
      await writeFile(file+'.json',JSON.stringify(sample,null,2));
      await page.screenshot({path:file+'.png'});
      if(sample.status!=='NO_CANDIDATES_OBSERVED')failures.push([width,height,state,sample.candidates]);
    };
    await capture('open','#home');
    const shift=page.locator('#shift');
    await shift.focus();
    await shift.press('End');
    assert.equal(await shift.inputValue(),'6');
    assert.ok(Math.abs(await page.locator('#proof g').last().evaluate(g=>g.transform.baseVal[0].matrix.e)-6*600/420)<.01);
    await capture('adjust','#shift');
    await page.locator('#reset').click();
    assert.equal(await shift.inputValue(),'0');
    await capture('reset','#reset');
    assert.equal(await page.locator('#proof g').last().evaluate(g=>g.transform.baseVal[0].matrix.e),0);
    await page.locator('#export').scrollIntoViewIfNeeded();
    await capture('export','#export');
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    // Exercise pointer reversal independently from the matched keyboard captures.
    await shift.scrollIntoViewIfNeeded();
    const box=await shift.boundingBox();
    const y=box.y+box.height/2;
    await page.mouse.move(box.x+box.width/2,y);
    await page.mouse.down();
    for(const [x,mm] of [[box.x+1,-6],[box.x+box.width-1,6],[box.x+box.width/2,0]]){
      await page.mouse.move(x,y,{steps:3});
      assert.equal(Number(await shift.inputValue()),mm);
      const movement=await page.locator('#proof g').last().evaluate(g=>g.transform.baseVal[0].matrix.e);
      assert.ok(Math.abs(movement-mm*600/420)<.01);
      const during=await auditLivePreview(page,{control:'#shift',result:'#proof svg'});
      if(during.status!=='NO_CANDIDATES_OBSERVED')failures.push([width,height,'drag',during.candidates]);
    }
    await page.mouse.up();
    await page.close();
  }
  assert.deepEqual(failures,[]);
  console.log('Live proof stayed visible across five viewport and text configurations');
}finally{await browser.close()}
