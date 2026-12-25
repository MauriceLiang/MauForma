import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {mkdir} from 'node:fs/promises';

const browser = await chromium.launch();
try {
  const dir='sightline-browser-artifacts';
  await mkdir(dir,{recursive:true});
  const source=await browser.newPage({viewport:{width:1200,height:850}});
  await source.goto(new URL('../laboratory/examples/tide/index.html',import.meta.url).href);
  const capture=async()=>({name:'view.png',mimeType:'image/png',buffer:await source.screenshot()});
  const a=await capture();
  await source.locator('#hour').press('End');
  const b=await capture();
  await source.setViewportSize({width:390,height:850});
  const mobile=await capture();
  const page=await browser.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
  await page.goto(new URL('../laboratory/diagnostics/sightline.html',import.meta.url).href);
  const inputs=page.locator('[type=file]'), mode=page.locator('#mode');
  const wipe=page.locator('[value=wipe]');
  assert.ok(await wipe.evaluate(e=>e.disabled));
  await inputs.first().setInputFiles(a);
  await inputs.last().setInputFiles(b);
  await page.waitForSelector('input[value=wipe]:enabled',{state:'attached'});
  for(const [name,filter] of [['mono','grayscale(1)'],['blur','blur(6px)'],['normal','none']]){
    await mode.locator('[value='+name+']').check();
    assert.equal(await page.locator('img').first().evaluate(e=>getComputedStyle(e).filter),filter);
  }
  await mode.locator('[value=small]').check();
  assert.equal(await page.locator('img').first().evaluate(e=>e.clientWidth),300);
  await mode.locator(':checked').press('ArrowRight');
  assert.ok(await wipe.isChecked());
  await page.locator('[type=range]').press('ArrowRight');
  assert.match(await page.locator('.sheet').last().evaluate(e=>getComputedStyle(e).clipPath),/51%/);
  await page.screenshot({path:dir+'/wipe.png',fullPage:true});
  for(const width of [1280,390,320]){
    await page.setViewportSize({width,height:800});
    await page.evaluate(w=>document.documentElement.style.fontSize=w===320?'200%':'100%',width);
    const [first,second]=await page.locator('img').evaluateAll(imgs=>imgs.map(i=>i.getBoundingClientRect().toJSON()));
    assert.deepEqual(first,second);
    assert.ok(first.width>0&&first.right<=width);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.screenshot({path:dir+'/wipe-'+width+'.png',fullPage:true});
  }
  await inputs.last().setInputFiles(mobile);
  await page.getByText(/两图尺寸不同/).waitFor();
  assert.ok(await wipe.evaluate(e=>e.disabled));
  assert.equal(await mode.locator(':checked').inputValue(),'normal');
  await page.setViewportSize({width:320,height:760});
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await inputs.last().setInputFiles({...b,buffer:Buffer.from('broken')});
  await page.getByText(/读取失败/).waitFor();
  await page.locator('#clear').click();
  assert.equal(await page.locator('img').count(),0);
  assert.ok(await inputs.first().evaluate(e=>document.activeElement===e));
  assert.ok(await page.locator('#clear').isDisabled());
  assert.deepEqual(errors,[]);
  console.log('Sightline: local images, filters, wipe, mismatch, decode errors and clear passed');
} finally {await browser.close()}
