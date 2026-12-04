#!/usr/bin/env node
/** Run full-shell and control audits together, including a full-page screenshot on request. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {auditPageComposition} from './audit_page_composition.mjs';
import {auditFormControls} from './audit_form_controls.mjs';

export async function auditPageDesign(page,{selector='body'}={}){
 const [composition,forms]=await Promise.all([auditPageComposition(page,{selector}),auditFormControls(page,{selector})]);
 const missing=composition.status==='NOT_AUDITED'||forms.status==='NOT_AUDITED';
 return {verification:'NOT_VERIFIED',status:missing?'NOT_AUDITED':composition.candidates.length||forms.candidates.length?'REVIEW_REQUIRED':'NO_CANDIDATES_OBSERVED',composition,forms,scope:'Whole-page and control candidates; separate semantic, source, interaction and visual review required.'};
}
async function cli(){
 const args=process.argv.slice(2),opts={};for(let i=0;i<args.length;i+=2)opts[args[i].slice(2)]=args[i+1];
 if(!opts.url)throw Error('Usage: --url URL [--width 1280] [--height 900] [--font 100] [--selector body] [--out report.json] [--screenshot local.png]');
 const {chromium}=await import('playwright'),browser=await chromium.launch({headless:true});
 try{const page=await browser.newPage({viewport:{width:Number(opts.width||1280),height:Number(opts.height||900)}});await page.goto(opts.url,{waitUntil:'domcontentloaded'});
 if(opts.font)await page.evaluate(n=>document.documentElement.style.fontSize=n+'%',Number(opts.font));
 const result=await auditPageDesign(page,{selector:opts.selector||'body'});
 if(opts.screenshot)await page.screenshot({path:path.resolve(opts.screenshot),fullPage:true});
 if(opts.out)fs.writeFileSync(path.resolve(opts.out),JSON.stringify(result,null,2)+'\n');
 console.log(JSON.stringify(result,null,2));process.exitCode=result.status==='NOT_AUDITED'?2:result.status==='REVIEW_REQUIRED'?1:0;
 }finally{await browser.close()}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))cli().catch(e=>{console.error(e);process.exitCode=2});
