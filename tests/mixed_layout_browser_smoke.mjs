import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {auditPageComposition} from '../verification/tools/audit_page_composition.mjs';

const browser=await chromium.launch({headless:true});
try {
 const page=await browser.newPage();
 const codes=async()=> (await auditPageComposition(page)).candidates
  .map(c=>c.code).filter(code=>/^(GRID_PEER_GAP|GRID_SINGLE_BEFORE_SPAN|FIELD_ACTION_DISTANCE)_REVIEW$/.test(code)).sort();
 await page.setContent(`<style>
 main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;align-items:start}
 section{border:1px solid;min-height:100px}
 .wide{grid-column:1/-1;display:flex}
 input{min-width:0;flex:1;height:32px}button{height:36px}
 details[open]{min-height:190px}
 .grouped .wide{max-width:540px}
 @media(max-width:700px){main{grid-template-columns:1fr}}
 </style><main><section>重试次数</section><section><details open><summary>网页搜索</summary>服务配置</details></section>
 <section class="wide"><input placeholder="命令"><button>添加</button></section>
 <section id="about">关于</section><section class="wide">导出 / 导入定义</section></main>`);
 for(const width of [1440,390,1440]){
  await page.setViewportSize({width,height:900});
  assert.deepEqual(await codes(),width===390?[]:['FIELD_ACTION_DISTANCE_REVIEW','GRID_PEER_GAP_REVIEW','GRID_SINGLE_BEFORE_SPAN_REVIEW']);
 }
 await page.click('summary');
 await page.evaluate(()=>{
  const main=document.querySelector('main');
  main.classList.add('grouped');
  main.append(document.querySelector('#about'));
 });
 assert.deepEqual(await codes(),[]);
 console.log('Mixed layout regression PASS');
} finally {await browser.close()}
