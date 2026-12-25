import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdtemp,readFile,writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {chromium} from 'playwright';

// Scores below only exercise ballot transport. Never import them into a study.
const root=await mkdtemp(path.join(tmpdir(),'review-test-'));
const file=name=>path.join(root,name);
const tool=(...args)=>execFileSync('python3',['verification/evaluation/blind_review.py',...args],{encoding:'utf8'});
const browser=await chromium.launch();
try{
  const page=await browser.newPage({viewport:{width:1000,height:720}});
  const errors=[];
  page.on('pageerror',error=>errors.push(String(error)));
  let review=process.argv[2];
  if(!review){
    const runs=[];
    for(const id of ['secret-first','secret-second']){
      await page.setContent('<p>Neutral sample</p>');
      await page.screenshot({path:file(id+'.png')});
      runs.push({id,captures:[id+'.png',id+'.png']});
    }
    await writeFile(file('data.json'),JSON.stringify({runs,states:['Opening','Adjusted']}));
    review=file('packet');
    tool('pack',file('data.json'),review);
  }
  const order=JSON.parse(await readFile(path.join(review,'order.json'),'utf8'));
  await page.goto(pathToFileURL(path.join(review,'review.html')).href);
  await page.locator('#frame').evaluate(img=>img.decode());
  const fits=()=>page.locator('figure').evaluate(box=>
    box.scrollHeight<=box.clientHeight+1&&box.scrollWidth<=box.clientWidth+1);
  assert.ok(await fits());
  await page.screenshot({path:file('desktop.png')});
  console.log('Local reviewer screenshots',root);
  assert.ok(await page.locator('#save').isDisabled());
  await page.locator('#states button').nth(1).click();
  for(const [index,alias] of Object.keys(order.order).entries()){
    await page.getByRole('button',{name:alias,exact:true}).click();
    assert.equal(await page.locator('#states button').nth(1).getAttribute('aria-pressed'),'true');
    await page.locator('#frame').evaluate(img=>img.decode());
    await page.locator('#frame').press('Enter');
    assert.equal(await page.locator('#frame').getAttribute('aria-pressed'),'true');
    await page.locator('#frame').press('Space');
    const groups=page.locator('form:visible fieldset');
    assert.equal(await groups.count(),8);
    for(const group of await groups.all()){
      await group.getByRole('radio').nth(index*4).check();
      await group.getByRole('textbox').fill('Fixture only '+index);
    }
    await page.evaluate(()=>window.scrollTo(0,0));
  }
  assert.ok(await page.locator('#save').isEnabled());
  const event=page.waitForEvent('download');
  await page.locator('#save').click();
  await (await event).saveAs(file('ratings.json'));
  const decoded=JSON.parse(tool('decode',path.join(review,'order.json'),file('ratings.json')));
  assert.equal(decoded.ratings.length,2);
  for(const [index,run] of Object.values(order.order).entries()){
    const row=decoded.ratings.find(r=>r.run_id===run.id);
    assert.deepEqual(row.dimensions.visualCraft,{score:index*4,evidence:'Fixture only '+index});
  }
  await page.setViewportSize({width:320,height:568});
  await page.evaluate(()=>window.scrollTo(0,0));
  await page.screenshot({path:file('mobile.png')});
  assert.ok(await fits());
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.deepEqual(errors,[]);
  console.log('State switching, zoom, scoring, offline download and decoding passed');
}finally{await browser.close()}
