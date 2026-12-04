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
 for(const width of [1280,390]){
  const page=await browser.newPage({viewport:{width,height:900}}),errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.goto("http://127.0.0.1:"+server.address().port+"/laboratory/");
  await page.locator(".entry").first().waitFor();
  assert.equal(await page.locator(".entry").count(),catalog.entries.filter(e=>e.launch==="static").length);
  await page.locator("#kind").selectOption("design-study");
  assert.equal(await page.locator(".entry").count(),7);
  await page.locator("#query").fill("continuity");
  assert.equal(await page.locator(".entry").count(),1);
  assert.equal(await page.locator(".entry a").getAttribute("href"),"../laboratory/examples/design-studies/continuity/index.html");
  await page.locator("#query").fill("no-such-lab-xyz");
  assert.equal(await page.locator(".entry").count(),0);
  await page.locator("#query").clear();await page.locator("#kind").selectOption("");
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2));
  assert.deepEqual(errors,[]);await page.close();
 }
 console.log("Laboratory navigation and filtering PASS (catalog only)");
}finally{await browser.close();await new Promise(r=>server.close(r))}
