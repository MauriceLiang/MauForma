import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {mkdir,writeFile} from 'node:fs/promises';
import {auditImageFraming} from '../verification/tools/audit_image_framing.mjs';

const dir='framing-browser-artifacts';
const browser=await chromium.launch();
try{
  await mkdir(dir,{recursive:true});
  const page=await browser.newPage({reducedMotion:'reduce'});
  const audit=options=>auditImageFraming(page,options);
  const fixture='<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200"><rect width="400" height="200" fill="navy"/></svg>';
  await page.setContent(`<style>body{margin:0}img{display:block;width:200px;height:200px;object-fit:cover}
    h1{position:absolute;margin:0;top:20px;left:135px;font-size:20px}</style>
    <div><img src="data:image/svg+xml,${encodeURIComponent(fixture)}"></div><h1>Title</h1>`);
  const target={image:'img',region:[.8,.1,.1,.2],avoid:'h1'};
  await assert.rejects(audit({...target,region:[0,0,1.5,1]}));
  const cropped=await audit(target);
  assert.equal(cropped.visibleFraction,0);
  assert.equal(cropped.candidates[0].code,'SUBJECT_CROPPED');
  const style=rules=>page.locator('img').evaluate((el,r)=>Object.assign(el.style,r),rules);
  await style({objectPosition:'100% 50%'});
  const covered=await audit(target);
  assert.equal(covered.visibleFraction,1);
  assert.equal(covered.candidates[0].code,'SUBJECT_FOREGROUND_INTERSECTION');
  await style({objectFit:'contain',padding:'10px',border:'2px solid'});
  const contained=await audit(target);
  assert.equal(contained.status,'NO_CANDIDATES_OBSERVED');
  assert.equal(contained.subject.left,172);
  assert.equal(contained.subject.top,72);
  assert.equal(contained.verification,'NOT_VERIFIED');
  await page.locator('div').evaluate(el=>el.style.cssText='width:182px;overflow:hidden');
  assert.equal((await audit(target)).visibleFraction,.5);
  await style({transform:'rotate(4deg)'});
  assert.equal((await audit(target)).status,'NOT_AUDITED');
  assert.equal((await audit({...target,image:'aside'})).status,'NOT_AUDITED');

  // The lighthouse, including the lantern and tower base, in the original 1942 x 809 image.
  const coast={image:'.coast img',region:[1688/1942,94/809,52/1942,128/809],avoid:'nav,.brand,#bay,.measure'};
  const route=new URL('../laboratory/examples/tide/index.html',import.meta.url).href;
  await page.goto(route);
  const failures=[];
  for(const [width,height,font] of [[320,568,100],[320,900,200],[390,844,100],[650,900,100],[651,900,100],[768,1024,100],[1280,720,100],[1920,1080,100]]){
    await page.setViewportSize({width,height});
    await page.evaluate(n=>document.documentElement.style.fontSize=n+'%',font);
    const result=await audit(coast);
    const file=dir+'/'+width+'-'+font;
    await writeFile(file+'.json',JSON.stringify(result,null,2));
    await page.screenshot({path:file+'.png'});
    if(result.status!=='NO_CANDIDATES_OBSERVED'||result.foregroundCount!==4)
      failures.push({width,font,reason:result.reason,candidates:result.candidates});
  }
  await page.route('**/sound.webp',r=>r.abort());
  await page.reload();
  assert.equal((await audit(coast)).status,'NOT_AUDITED');
  await page.locator('#hour').press('End');
  assert.equal(await page.locator('time').textContent(),'24:00');
  assert.match(await page.locator('#height').textContent(),/1.02/);
  assert.deepEqual(failures,[]);
  console.log('Image framing geometry, foreground, responsive crops and unavailable media passed');
}finally{await browser.close()}
