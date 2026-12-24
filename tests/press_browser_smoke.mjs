import {chromium} from 'playwright';
import {mkdir,readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';

const dir='press-browser-artifacts';
await mkdir(dir,{recursive:true});
const browser=await chromium.launch();
try {
  for(const width of [1360,390,320]){
    const page=await browser.newPage({viewport:{width,height:900},reducedMotion:'reduce'});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    const open=name=>page.goto(new URL('../laboratory/examples/press/'+name+'.html',import.meta.url).href);
    const $=s=>page.locator(s);
    async function inspect(name){
      await page.screenshot({path:dir+'/'+name+'-'+width+'.png',fullPage:true});
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),name+width);
    }
    await open('gallery');
    await inspect('gallery');
    const prints=await $('article svg').evaluateAll(els=>els.map(el=>el.getBoundingClientRect().toJSON()));
    assert.ok(Math.abs(prints[0].width/prints[1].width-42/50)<.01);
    if(width>700)assert.ok(Math.max(...prints.map(p=>p.bottom))-Math.min(...prints.map(p=>p.bottom))<2);
    await $('#size').click();
    assert.equal(await $('article button').first().getAttribute('id'),'pool');
    await $('#pool').press('Enter');
    await inspect('detail');
    await page.keyboard.press('Escape');
    assert.equal(await page.evaluate(()=>document.activeElement.id),'pool');
    await $('#pool').click();
    await $('#open').click();
    await $('#work').waitFor();
    assert.equal(await $('#work :checked').inputValue(),'pool');
    await inspect('studio');
    await $('#shift').press('ArrowRight');
    await $('.plate input').first().uncheck();
    await $('#work :checked').press('ArrowRight');
    assert.equal(await $('#shift').inputValue(),'0');
    await $('#work [value=pool]').check();
    assert.equal(await $('#shift').inputValue(),'0.5');
    assert.equal(await $('#proof g').first().evaluate(g=>getComputedStyle(g).opacity),'0');
    const download=page.waitForEvent('download');
    await $('#export').click();
    const file=await download;
    assert.equal(file.suggestedFilename(),'pool.svg');
    const svg=await readFile(await file.path(),'utf8');
    assert.match(svg,/translate\(0.6 0\)/);
    assert.ok(!svg.includes('#004d42'));
    await $('.plate input').last().uncheck();
    assert.ok(await $('#export').isDisabled());
    await $('#reset').click();
    assert.equal(await $('#proof g').count(),2);
    assert.equal(await $('#proof g').first().evaluate(g=>getComputedStyle(g).opacity),'1');
    await $('#home').click();
    await $('#pool').waitFor();
    assert.equal(await page.evaluate(()=>document.activeElement.id),'pool');
    assert.equal(await $('article button').first().getAttribute('id'),'pool');
    await open('queue');
    await inspect('queue');
    assert.match(await $('#finish').innerText(),/跨班 10 分/);
    if(width<720)assert.ok(await $('.caption').first().isVisible());
    const spans=await $('.block').evaluateAll(els=>els.map(el=>el.getBoundingClientRect().width));
    assert.ok(Math.abs(spans[0]/spans[1]-60/80)<.01);
    await $('#start [value="08:00"]').check();
    await $('button[aria-label=提前花期]').press('Enter');
    assert.match(await $('#finish').innerText(),/全部按期/);
    assert.equal(await page.evaluate(()=>document.activeElement.ariaLabel),'提前花期');
    await $('#reset').click();
    assert.match(await $('#finish').innerText(),/跨班 10 分/);
    assert.deepEqual(errors,[]);
    await page.close();
  }
  console.log('Press studies passed at 1360, 390 and 320px');
} finally {await browser.close()}
