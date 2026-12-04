/** Local pinned Glisse build, actual optical path and representative controls. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import {chromium} from 'playwright';
const root=path.resolve('examples/glisse-showcase/dist'),out=path.resolve('glisse-showcase-browser-artifacts');
fs.mkdirSync(out,{recursive:true});
const types={'.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.html':'text/html'};
const server=http.createServer((req,res)=>{const u=new URL(req.url,'http://localhost');const file=path.resolve(root,'.'+(u.pathname==='/'?'/index.html':u.pathname));if(!file.startsWith(root+path.sep)){res.writeHead(403).end();return}try{res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream'});res.end(fs.readFileSync(file))}catch{res.writeHead(404).end()}});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const browser=await chromium.launch({headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const results=[];
try{
 for(const width of [1280,390]){
  const page=await browser.newPage({viewport:{width,height:900},colorScheme:'light',reducedMotion:'reduce'});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())});
  await page.goto('http://127.0.0.1:'+server.address().port+'/');
  await page.locator('#reference-glass').waitFor();
  await page.getByText('切换背景',{exact:true}).click();
  await page.waitForFunction(()=>{const img=document.querySelector('img[data-glisse-backdrop]');return img?.complete&&img.naturalWidth>0&&img.src.endsWith('calibration.svg')});
  await page.waitForFunction(()=>{const c=document.querySelector('#reference-glass .lg-drawn canvas');if(!c||!c.width||!c.height)return false;const px=c.getContext('2d')?.getImageData(Math.floor(c.width/2),Math.floor(c.height/2),1,1).data;return px&&px[3]>0},{},{timeout:15000});
  await page.waitForTimeout(250);
  const surface=page.locator('#reference-glass'),on=await surface.screenshot({path:path.join(out,'calibration-on-'+width+'.png')});
  const optical=await surface.locator('.lg-drawn canvas').evaluate(c=>({width:c.width,height:c.height,alpha:c.getContext('2d').getImageData(Math.floor(c.width/2),Math.floor(c.height/2),1,1).data[3]}));
  assert.ok(optical.alpha>0,'actual optical canvas contains sampled pixels');
  await page.getByRole('switch',{name:'真实折射'}).click();
  await page.waitForFunction(()=>document.documentElement.dataset.glisseRefraction==='off');
  await page.waitForTimeout(350);
  const off=await surface.screenshot({path:path.join(out,'calibration-off-'+width+'.png')});
  assert.notDeepEqual(on,off,'on and off should visibly differ on fixed calibration fixture; not a full optical quality score');
  await page.getByRole('switch',{name:'真实折射'}).click();
  await page.getByText('切换透镜',{exact:true}).count(); // the actual button is named by aria-label
  await page.getByRole('button',{name:'切换透镜'}).click();
  assert.equal(await surface.evaluate(el=>el.classList.contains('lens')),true);
  await page.getByRole('button',{name:'切换透镜'}).click();
  await page.getByText('Regular',{exact:true}).click();
  assert.equal(await surface.getAttribute('data-variant'),'regular');
  await page.getByRole('button',{name:'深色模式'}).click();
  assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');
  await page.screenshot({path:path.join(out,'material-dark-'+width+'.png'),fullPage:true});
  await page.getByText('组件交互',{exact:true}).click();
  await page.getByRole('button',{name:'主要操作'}).click();
  assert.equal(await page.getByRole('status').textContent(),'已触发主要操作');
  await page.getByRole('textbox',{name:'名称'}).fill('MauForma');
  assert.equal(await page.getByRole('textbox',{name:'名称'}).inputValue(),'MauForma');
  const sw=page.getByRole('switch',{name:'示例开关'});const before=await sw.getAttribute('aria-checked');await sw.click();assert.notEqual(await sw.getAttribute('aria-checked'),before);
  await page.screenshot({path:path.join(out,'controls-'+width+'.png'),fullPage:true});
  await page.getByText('导航与浮层',{exact:true}).click();
  await page.getByRole('button',{name:'对话框',exact:true}).click();
  await page.getByText('移除本地示例？',{exact:true}).waitFor();
  await page.getByRole('button',{name:'取消',exact:true}).click();
  await page.getByRole('button',{name:'模态面板',exact:true}).click();
  await page.getByText('组件详情',{exact:true}).waitFor();
  await page.keyboard.press('Escape');
  await page.getByText('组件详情',{exact:true}).waitFor({state:'hidden'});
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'no page overflow');
  assert.deepEqual(errors,[]);
  results.push({width,optical,changedScreenshot:true,status:'DEMO_ONLY'});
  await page.close();
 }
 fs.writeFileSync(path.join(out,'report.json'),JSON.stringify({results,limitations:['Chromium SwiftShader only','on/off screenshot difference and sampled pixels, not Apple-equivalence or independent aesthetic review','Safari, Firefox and physical GPU NOT TESTED']},null,2));
 console.log('Glisse pinned-source preview: actual marked-media canvas, on/off captures and component interactions PASS (DEMO ONLY)');
}finally{await browser.close();await new Promise(resolve=>server.close(resolve))}
