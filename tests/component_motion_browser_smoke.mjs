/** Real Chromium checks for 5 distinct local component motion mechanisms, not page transitions. */
import {chromium} from 'playwright';
import path from 'node:path';
import fs from 'node:fs';
import {fileURLToPath,pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const dir=path.dirname(fileURLToPath(import.meta.url));
const url=pathToFileURL(path.join(dir,'../laboratory/diagnostics/component-motion-lab.html')).href;
// Sample in the page from the click so automation latency cannot hide early frames.
async function sampleOnClick(control, selector, axis) {
  await control.evaluate((button, {selector,axis}) => {
    button.addEventListener('click', () => {
      const el = document.querySelector(selector);
      el.motionSamples = new Promise(resolve => {
        const samples = [];
        function sample() {
          samples.push(axis === 'translateX' ? new DOMMatrix(getComputedStyle(el).transform).m41 :
            el.getBoundingClientRect()[axis]);
          if (el.getAnimations().length && samples.length < 120) requestAnimationFrame(sample);
          else resolve(samples);
        }
        requestAnimationFrame(sample);
      });
    }, {once:true});
  }, {selector,axis});
}

async function checkTrackMotion(page, pref) {
  await page.goto(new URL('track-motion.html',url).href);
  await page.click('#queue');
  const delays = await page.locator('#tracks button').evaluateAll(rows =>
    rows.map(row => getComputedStyle(row).animationDelay));
  assert.deepEqual(delays, pref === 'reduce' ? ['0s','0s','0s'] : ['0s','0.04s','0.08s']);
  const first = await page.evaluate(() => {
    document.querySelector('#next').click();
    const panel = document.querySelector('main');
    return [document.querySelector('h1').textContent, getComputedStyle(panel).backgroundColor,
      document.querySelector('#art').getAnimations().length];
  });
  assert.deepEqual(first, pref === 'reduce' ? ['Afterglow','rgb(119, 52, 38)',0] :
    ['Afterglow','rgb(34, 81, 100)',1]);
  await page.evaluate(async () => {
    document.querySelector('#next').click();
    await Promise.all(document.getAnimations().map(animation => animation.finished));
  });
  assert.equal(await page.textContent('h1'),'Pine Shadow');
  assert.equal(await page.locator('main').evaluate(el => getComputedStyle(el).backgroundColor),'rgb(37, 84, 64)');
  const slider = page.locator('input');
  const {x,y,width,height} = await slider.boundingBox();
  await page.mouse.move(x + 8, y + height / 2);
  await page.mouse.down();
  for (const fraction of [.8,.3]) {
    await page.mouse.move(x + width * fraction, y + height / 2);
    const value = Number(await slider.inputValue());
    assert.ok(Math.abs(value - fraction * 100) < 6);
    assert.equal(await page.textContent('output'),value + '%');
  }
  await page.mouse.up();
  await slider.press('End');
  assert.equal(await page.textContent('output'),'100%');
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
}

async function run(){
 const browser=await chromium.launch({headless:true});
 const out=path.resolve('component-motion-browser-artifacts');fs.mkdirSync(out,{recursive:true});
 try {
  for(const width of [1280,390]){
   for(const pref of ['no-preference','reduce']){
    const page=await browser.newPage({viewport:{width,height:850},reducedMotion:pref});
    await page.goto(url);
    for(const level of ['none','balanced']){
     await page.locator('[data-level="'+level+'"]').click();
     const moving=level==='balanced' && pref==='no-preference';
     await page.waitForTimeout(290); // settle any previous reverse transition
     const initial=await page.locator('#indicator').evaluate(x=>x.getBoundingClientRect().left);
     await sampleOnClick(page.locator('#tab-activity'),'#indicator','left');
     await page.locator('#tab-activity').click();
     assert.equal(await page.locator('#tab-result').innerText(),'展示最近活动');
     assert.equal(await page.locator('#tab-activity').getAttribute('aria-selected'),'true');
     const duration=await page.locator('#indicator').evaluate(x=>parseFloat(getComputedStyle(x).transitionDuration));
     assert.equal(duration>0,moving,'indicator transition mismatch');
     const positions=await page.locator('#indicator').evaluate(el=>el.motionSamples);
     const final=await page.locator('#indicator').evaluate(x=>x.getBoundingClientRect().left);
     assert.ok(final>initial+10,'tab indicator must move to different position');
     if(moving)assert.ok(positions.some(mid=>mid>initial+1 && mid<final-1),'indicator must pass through an intermediate position');
     await page.locator('#tab-summary').click();
     assert.equal(await page.locator('#tab-result').innerText(),'展示概览信息');
     const a=page.locator('#accordion');
     const panel=page.locator('#reveal');
     assert.equal(await a.getAttribute('aria-expanded'),'false');
     await sampleOnClick(a,"#reveal","height");
     await a.click();
     assert.equal(await a.getAttribute('aria-expanded'),'true');
     const disclosureDuration=await panel.evaluate(x=>parseFloat(getComputedStyle(x).transitionDuration));
     assert.equal(disclosureDuration>0,moving,'accordion transition mismatch');
     const heights=await panel.evaluate(el=>el.motionSamples);
     const fullyOpen=(await panel.boundingBox()).height;
     assert.ok(fullyOpen>35,'expanded disclosure must take space');
     if(moving)assert.ok(heights.some(h=>h>1 && h<fullyOpen-1),'disclosure must actually open through intermediate geometry: '+heights);
     await a.click();
     await page.waitForTimeout(320);
     assert.ok((await panel.boundingBox()).height<1,'disclosure must collapse');
     const sw=page.locator('#switch'),thumb=page.locator('#thumb');
     await sampleOnClick(sw,'#thumb','translateX');
     await sw.click();
     assert.equal(await sw.getAttribute('aria-checked'),'true');
     assert.equal(await page.locator('#switch-label').innerText(),'自动刷新：开启');
     const thumbDuration=await thumb.evaluate(x=>parseFloat(getComputedStyle(x).transitionDuration));
     assert.equal(thumbDuration>0,moving,'switch motion mismatch');
     const offsets=await thumb.evaluate(el=>el.motionSamples);
     const thumbEnd=await thumb.evaluate(x=>new DOMMatrix(getComputedStyle(x).transform).m41);
     assert.ok(thumbEnd>15,'thumb must track state');
     if(moving)assert.ok(offsets.some(x=>x>1 && x<thumbEnd-1),'switch thumb must move through intermediate positions');
     await sw.click();
     assert.equal(await sw.getAttribute('aria-checked'),'false');
     const prev=await page.locator('#records li').count();
     await page.locator('#add-record').click();
     assert.equal(await page.locator('#records li').count(),prev+1);
     const row=page.locator('#records li').last();
     const rowDuration=await row.evaluate(x=>parseFloat(getComputedStyle(x).animationDuration));
     assert.equal(rowDuration>0,moving,'record appearance motion mismatch');
     await page.locator('#confirm').click();
     assert.equal(await page.locator('#toast').innerText(),'模拟保存成功');
     const toastDuration=await page.locator('#toast').evaluate(x=>parseFloat(getComputedStyle(x).animationDuration));
     assert.equal(toastDuration>0,moving,'outcome feedback mismatch');
     const card=page.locator('#showcard');
     await page.locator('#confirm').focus();
     const beforeFocus=await card.evaluate(x=>getComputedStyle(x).borderColor);
     await card.focus();
     const afterFocus=await card.evaluate(x=>getComputedStyle(x).borderColor);
     if(moving)await page.waitForTimeout(290);
     const settledFocus=await card.evaluate(x=>getComputedStyle(x).borderColor);
     assert.notEqual(beforeFocus,settledFocus,'focused discovery card must visibly differ');
     assert.equal(await card.evaluate(x=>document.activeElement===x),true,'card focus must stay reachable');
     const widthOverflow=await page.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth+1);
     assert.equal(widthOverflow,false,'Unexpected horizontal overflow');
    }
    if(pref==='no-preference'){
      await page.locator('[data-level=balanced]').click();
      await page.locator('#reduce').check();
      await page.locator('#tab-activity').click();
      assert.equal(await page.locator('#indicator').evaluate(x=>parseFloat(getComputedStyle(x).transitionDuration)),0,'manual reduce motion must disable indicator');
      assert.equal(await page.locator('#tab-result').innerText(),'展示最近活动');
    }
    await page.screenshot({path:path.join(out,width+'-'+pref+'.png'),fullPage:true});
    await checkTrackMotion(page,pref);
    await page.close();
   }
  }
  console.log('Component motion Chromium PASS: tabs indicator + accordion + toggle + list insertion + status feedback; normal/reduced/none, 1280/390');
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exit(1)});
