import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {mkdir,readFile,writeFile} from 'node:fs/promises';
import http from 'node:http';
import path from 'node:path';
import {auditSurfaceEdges} from '../verification/tools/audit_surface_edges.mjs';
import {auditTitlePrefixes} from '../verification/tools/audit_title_prefixes.mjs';
import {auditLabelCollisions} from '../verification/tools/audit_label_collisions.mjs';
import {auditPageDesign} from '../verification/tools/audit_page_design.mjs';
import {auditExistingVisualDefects} from '../verification/tools/audit_existing_visual_defects.mjs';

const root=path.resolve('laboratory');
const server=http.createServer(async(req,res)=>{
  const file=path.resolve(root,'.'+new URL(req.url,'http://localhost').pathname);
  const type={'.html':'text/html','.css':'text/css','.js':'text/javascript','.json':'application/json','.webp':'image/webp'}[path.extname(file)];
  if(!file.startsWith(root+path.sep)||!type)return res.writeHead(404).end();
  try{
    const content=await readFile(file);
    res.writeHead(200,{'Content-Type':type}).end(content);
  }catch{res.writeHead(404).end()}
});
const routes={index:'index.html',gallery:'examples/press/gallery.html',studio:'examples/press/studio.html',
  queue:'examples/press/queue.html',tide:'examples/tide/index.html',viewer:'diagnostics/sightline.html'};
const dir='quality-browser-artifacts';
await mkdir(dir,{recursive:true});
const failures=[];
const browser=await chromium.launch();
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
try{
  for(const [width,font] of [[1440,100],[390,100],[320,200]]){
    const page=await browser.newPage({viewport:{width,height:900},reducedMotion:'reduce'});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    async function review(name){
      const id=name+'-'+width;
      const [edges,titles,labels,design,existing]=await Promise.all([
        auditSurfaceEdges(page),auditTitlePrefixes(page),auditLabelCollisions(page),
        auditPageDesign(page),auditExistingVisualDefects(page)
      ]);
      const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
      const report={edges,titles,labels,design,existing,overflow};
      // Capture the document and the actual scrolling surface, including modal overflow.
      const scroller=page.locator(name==='detail'?'dialog':name==='studio'?'section':'html');
      const scroll=async fraction=>scroller.evaluate((el,f)=>{
        el.scrollTop=f*(el.scrollHeight-el.clientHeight);
        return {top:el.scrollTop,end:el.scrollHeight-el.clientHeight,overflow:el.scrollWidth-el.clientWidth};
      },fraction);
      const start=await scroll(0);
      await writeFile(dir+'/'+id+'.json',JSON.stringify(report,null,2));
      await page.screenshot({path:dir+'/'+id+'.png',fullPage:true});
      if(start.end>0){
        await page.screenshot({path:dir+'/'+id+'-start.png'});
        for(const [position,fraction] of [['middle',.5],['end',1]]){
          const sample=await scroll(fraction);
          if(Math.abs(sample.top-sample.end*fraction)>1)failures.push([id,position,sample]);
          await page.screenshot({path:dir+'/'+id+'-'+position+'.png'});
        }
        await scroll(0);
      }
      const codes=items=>[...new Set(items.map(i=>i.code))];
      if(overflow||start.overflow>0)failures.push([id,'overflow',overflow,start]);
      if(await page.locator('h1:visible').count()!==1)failures.push([id,'page identity']);
      if(!edges.passed||!labels.passed||titles.candidates.length||design.forms.candidates.length)
        failures.push([id,codes(edges.issues),codes(labels.issues),titles.candidates,codes(design.forms.candidates)]);
      const defects=existing.issues.filter(i=>i.severity==='error');
      if(defects.length)failures.push([id,defects]);
      console.log(id,'review',codes(existing.issues).join(', '));
    }
    for(const [name,route] of Object.entries(routes)){
      await page.goto('http://127.0.0.1:'+server.address().port+'/'+route);
      if(name==='index')await page.locator('.entry').first().waitFor();
      await page.evaluate(n=>document.documentElement.style.fontSize=n+'%',font);
      await page.evaluate(()=>document.fonts.ready);
      await review(name);
      if(name==='studio'){
        const swatch=await page.locator('.plate i').first().boundingBox();
        assert.ok(Math.abs(swatch.width-swatch.height)<1);
        const proof=await page.locator('#proof').boundingBox();
        const caption=await page.locator('figcaption').boundingBox();
        assert.ok(caption.y-proof.y-proof.height>18,'caption clears registration marks');
      }
      if(name==='gallery'){
        await page.locator('#bloom').click();
        await review('detail');
        await page.keyboard.press('Tab');
        await page.keyboard.press('Tab');
        assert.equal(await page.evaluate(()=>document.activeElement.id),'open');
        await page.keyboard.press('Escape');
        assert.equal(await page.evaluate(()=>document.activeElement.id),'bloom');
      }
      if(name==='tide'){
        await page.locator('#work').click();
        await review('duty');
        assert.ok(await page.locator('#records').evaluate(body=>[...body.rows].every(row=>
          [...row.cells].every((cell,i)=>Math.abs(cell.getBoundingClientRect().x-
            body.closest('table').tHead.rows[0].cells[i].getBoundingClientRect().x)<1))));
      }
    }
    assert.deepEqual(errors,[]);
    await page.close();
  }
  assert.deepEqual(failures,[]);
  console.log('Laboratory layout checks passed for 24 rendered states');
}finally{await browser.close();server.close()}
