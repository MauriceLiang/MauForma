#!/usr/bin/env node
import { chromium } from 'playwright';
import { writeFileSync } from 'node:fs';
const [url,out,...args]=process.argv.slice(2);
const flag=(k,d)=>{const i=args.indexOf(k);return i<0?d:Number(args[i+1])};
const width=flag('--width',1440),height=flag('--height',900);
if(!url||!out||!/^https?:\/\//.test(url)||![width,height].every(v=>Number.isInteger(v)&&v>=200&&v<=4000)){console.error('usage: node audit_scroll_performance.mjs http://localhost:8000/ report.json [--width 1440 --height 900]');process.exit(2)}
const browser=await chromium.launch();
try{
 const page=await browser.newPage({viewport:{width,height}});const errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.goto(url,{waitUntil:'load'});await page.evaluate(()=>document.fonts?.ready);
 const data=await page.evaluate(async()=>{
 const intervals=[],longTasks=[],localStages=[];let observer=null;
 const supported=PerformanceObserver.supportedEntryTypes.includes('longtask');
 if(supported){observer=new PerformanceObserver(list=>{for(const e of list.getEntries())longTasks.push(e.duration)});observer.observe({entryTypes:['longtask']})}
 const max=Math.max(0,document.documentElement.scrollHeight-innerHeight);
 let prev=0,start=performance.now();
 await new Promise(resolve=>{function frame(now){if(prev)intervals.push(now-prev);prev=now;const p=Math.min(1,(now-start)/2200);window.scrollTo(0,max*p);if(p<1)requestAnimationFrame(frame);else resolve()}requestAnimationFrame(frame)});
 for(const e of observer?.takeRecords()||[])longTasks.push(e.duration);observer?.disconnect();
 for(const el of document.querySelectorAll('[data-stage],[data-reel-stage],[data-route]'))localStages.push({id:el.id||null,progress:el.dataset.progress||null});
 intervals.sort((a,b)=>a-b);const quantile=q=>intervals.length?intervals[Math.min(intervals.length-1,Math.floor((intervals.length-1)*q))]:null;
 const resources=performance.getEntriesByType('resource');return {samples:intervals.length,frameIntervalMs:{p50:quantile(.5),p95:quantile(.95),max:intervals.at(-1)??null,over50:intervals.filter(x=>x>50).length},longTasksSupported:supported,longTasksMs:longTasks,resourceCount:resources.length,transferBytesReported:resources.reduce((n,r)=>n+r.transferSize,0),decodedBodyBytesReported:resources.reduce((n,r)=>n+r.decodedBodySize,0),scrollMax:max,scrollReached:scrollY,overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1,localStages};
 });
 writeFileSync(out,JSON.stringify({status:'CAPTURED_FOR_REVIEW',url,viewport:{width,height},browser:browser.version(),errors,...data},null,2)+'\n');
 if(errors.length||data.overflow)process.exitCode=1;
}finally{await browser.close()}
