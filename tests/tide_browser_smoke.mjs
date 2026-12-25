import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {mkdir} from 'node:fs/promises';

const dir = 'tide-browser-artifacts';
await mkdir(dir, {recursive:true});
const browser = await chromium.launch();
try {
  for (const width of [1280,390,320]) {
    const page = await browser.newPage({viewport:{width,height:850}, reducedMotion:'reduce'});
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.goto(new URL('../laboratory/examples/tide/index.html',import.meta.url).href);
    const hour = page.locator('#hour');
    const text = selector => page.locator(selector).innerText();
    const fits = async () => assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await fits();
    await page.screenshot({path:dir+'/story-'+width+'.png',fullPage:true});
    assert.match(await text('#height'),/1.84/);
    await page.locator('#high').press('Enter');
    assert.equal(await text('time'),'18:00');
    assert.match(await text('#height'),/3.18/);
    await page.locator('#low').click();
    assert.equal(await text('time'),'12:00');
    assert.match(await text('#height'),/0.56/);
    for(let i=0;i<3;i++)await hour.press('ArrowRight');
    assert.match(await text('#direction'),/涨潮.*0.80/);
    await page.locator('#work').click();
    await fits();
    await page.screenshot({path:dir+'/field-'+width+'.png',fullPage:true});
    assert.match(await text('#priority'),/石浦站缺测/);
    assert.match(await text('#records .station:first-child'),/缺测/);
    assert.equal(await hour.inputValue(),'15');
    await hour.focus();
    for(let i=0;i<4;i++) await hour.press('ArrowLeft');
    assert.match(await text('#priority'),/北湾站缺测/);
    await page.locator('#explore').press('Enter');
    assert.equal(await text('#height'),'缺测');
    assert.equal(await text('time'),'11:00');
    await hour.press('ArrowRight');
    assert.match(await text('#direction'),/无前一小时/);
    const chart = await page.locator('canvas').boundingBox();
    await page.mouse.move(chart.x+chart.width/2,chart.y+40);
    await page.mouse.down();
    await page.mouse.move(chart.x+8+(chart.width-16)*.25,chart.y+40);
    await page.mouse.up();
    assert.equal(await text('time'),'06:00');
    await hour.press('End');
    assert.equal(await text('time'),'24:00');
    assert.deepEqual(errors,[]);
    await page.close();
  }
  console.log('Tide study: views, keyboard, gaps and viewport checks passed');
} finally { await browser.close(); }
