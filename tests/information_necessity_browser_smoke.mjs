import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {auditInformationNecessity} from '../verification/tools/audit_information_necessity.mjs';
import {auditPageComposition} from '../verification/tools/audit_page_composition.mjs';
const browser=await chromium.launch({headless:true});
try{
 const page=await browser.newPage({viewport:{width:1280,height:900}});
 await page.setContent('<title>学习中心</title><nav><a href="#library" aria-current="page" id="nav">知识中心</a><a href="#index" id="index">知识目录</a></nav><main><header class="page-heading"><h1 id="title">知识中心</h1><p id="intro">在这里浏览和学习知识。</p></header><nav><button role="tab" aria-selected="true" id="tab">主题学习</button></nav><div class="page-heading"><div><h2 id="sub">主题与内容学习</h2><p id="subintro">仅供一般教育。不会收集个人描述。</p></div><a href="#index" id="jump">浏览知识目录</a></div><p role="alert" id="notice">必要的安全说明和紧急操作指引。</p><section><h2 id="real">教学主题</h2><p>内容与具体来源。</p></section></main>');
 const before=await auditInformationNecessity(page);
 const has=(r,code,id)=>r.candidates.some(c=>c.code===code&&c.paths.includes(id));
 for(const [code,id] of [['PAGE_IDENTITY_NECESSITY_REVIEW','#title'],['NAV_HEADING_SEMANTIC_REVIEW','#sub'],['PAGE_INTRO_NECESSITY_REVIEW','#intro'],['PAGE_INTRO_NECESSITY_REVIEW','#subintro'],['NOTICE_PRESERVATION_REVIEW','#notice'],['DUPLICATE_NAV_ENTRY_REVIEW','#jump']])assert.ok(has(before,code,id),JSON.stringify(before));
 const combined=await auditPageComposition(page);assert.ok(has(combined,'PAGE_INTRO_NECESSITY_REVIEW','#intro'));
 await page.evaluate(()=>{
  document.querySelector('#title').parentElement.remove();
  document.querySelector('#sub').closest('.page-heading').remove();
  const h=document.createElement('h1');h.textContent='主题学习';h.style.cssText='position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)';document.querySelector('main').prepend(h);
  document.querySelector('#notice').append(' 不会收集个人描述。仅供一般教育。');
 });
 const after=await auditInformationNecessity(page);
 assert.ok(!after.candidates.some(c=>['PAGE_IDENTITY_NECESSITY_REVIEW','NAV_HEADING_SEMANTIC_REVIEW','PAGE_INTRO_NECESSITY_REVIEW','DUPLICATE_NAV_ENTRY_REVIEW'].includes(c.code)),JSON.stringify(after));
 assert.ok(has(after,'NOTICE_PRESERVATION_REVIEW','#notice'));
 assert.ok(await page.locator('main h1').count());
 await page.setContent('<title>Documentation</title><nav><a aria-current="page">Install</a></nav><main><article><h1 id="chapter">Install</h1><p id="scope">Requires version 3 or newer.</p><h2>Prerequisites</h2></article></main>');
 const editorial=await auditInformationNecessity(page);
 assert.ok(has(editorial,'PAGE_IDENTITY_NECESSITY_REVIEW','#chapter'));
 assert.ok(has(editorial,'PAGE_INTRO_NECESSITY_REVIEW','#scope'));
 // Candidates are not deletion instructions, including an appropriate article title.
 assert.equal(editorial.coverage.documentTitlePresent,true);
 await page.setContent('<main><a id="a" href="#sample-one">了解更多 →</a><a id="b" href="#sample-two">了解更多</a><a hidden href="#other">了解更多</a><a href="http://[">Read more</a></main>');
 const ambiguous=await auditPageComposition(page);
 assert.deepEqual(ambiguous.candidates.find(c=>c.code==='AMBIGUOUS_LINK_LABEL_REVIEW').paths,['#a','#b']);
 assert.ok(!JSON.stringify(ambiguous.candidates).includes('sample-two'));
 await page.locator('#b').evaluate(el=>el.href='#sample-one');
 assert.ok(!(await auditInformationNecessity(page)).candidates.some(c=>c.code==='AMBIGUOUS_LINK_LABEL_REVIEW'));
 await page.setContent('<main><a href="#reader">Read more</a><a href="#about">Read more</a></main>');
 assert.ok((await auditInformationNecessity(page)).candidates.some(c=>c.code==='AMBIGUOUS_LINK_LABEL_REVIEW'));
 console.log('Information necessity browser inventory PASS');
}finally{await browser.close()}
