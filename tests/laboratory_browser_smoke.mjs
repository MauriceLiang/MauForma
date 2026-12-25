import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import {chromium} from "playwright";
const root=process.cwd();
const server=http.createServer((req,res)=>{const url=new URL(req.url,"http://localhost");let p=path.resolve(root,"."+url.pathname);if(!p.startsWith(root+path.sep)){res.writeHead(403).end();return}if(fs.existsSync(p)&&fs.statSync(p).isDirectory())p=path.join(p,"index.html");try{const types={".html":"text/html",".js":"text/javascript",".css":"text/css",".json":"application/json"};res.writeHead(200,{"Content-Type":types[path.extname(p)]||"application/octet-stream"});res.end(fs.readFileSync(p))}catch{res.writeHead(404).end()}});
await new Promise(r=>server.listen(0,"127.0.0.1",r));
const browser=await chromium.launch({headless:true});
try{
 const catalog=JSON.parse(fs.readFileSync("laboratory/catalog.json","utf8"));
 for(const width of [1280,390,320]){
  const page=await browser.newPage({viewport:{width,height:900}}),errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.goto("http://127.0.0.1:"+server.address().port+"/laboratory/");
  await page.locator(".entry").first().waitFor();
  assert.equal(await page.locator(".entry").count(),catalog.entries.filter(e=>e.launch==="static").length);
  fs.mkdirSync('laboratory-browser-artifacts',{recursive:true});
  await page.locator('#split').press('Space');
  assert.ok(await page.locator('.stage').evaluate(el=>el.classList.contains('split')));
  await page.evaluate(()=>Promise.all(document.getAnimations().map(a=>a.finished)));
  const fits=await page.locator('.stage').evaluate(stage=>{
    const bounds=stage.getBoundingClientRect();
    return ['#red','#blue'].every(selector=>{
      const plate=stage.querySelector(selector).getBoundingClientRect();
      return plate.left>=bounds.left&&plate.right<=bounds.right&&plate.top>=bounds.top&&plate.bottom<=bounds.bottom;
    });
  });
  assert.ok(fits,'both separated plates fit at '+width);
  await page.screenshot({path:'laboratory-browser-artifacts/lab-'+width+'.png'});
  await page.locator('#kind input:checked').press('ArrowRight');
  assert.equal(await page.locator(".entry").count(),catalog.entries.filter(e=>e.launch==="static"&&e.kind==="design-study").length);
  assert.equal(await page.locator('.entry a[href$="tide/index.html"]').count(),1);
  await page.locator("#query").fill("continuity");
  assert.equal(await page.locator(".entry").count(),1);
  assert.equal(await page.locator(".entry a").getAttribute("href"),"../laboratory/examples/design-studies/continuity/index.html");
  await page.locator("#query").fill("光学仪器");
  assert.equal(await page.locator(".entry a").getAttribute("href"),"../laboratory/examples/design-studies/continuity/index.html");
  assert.equal(await page.locator("#items h3").count(),1);
  await page.locator("#query").fill("no-such-lab-xyz");
  assert.equal(await page.locator(".entry").count(),0);
  await page.locator('#clear').click();
  assert.equal(await page.locator('.entry').count(),catalog.entries.filter(e=>e.launch==='static').length);
  assert.equal(await page.evaluate(()=>document.activeElement.id),'query');
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2));
  assert.deepEqual(errors,[]);await page.close();
 }
 console.log("Laboratory navigation and filtering PASS (catalog only)");
}finally{await browser.close();await new Promise(r=>server.close(r))}
