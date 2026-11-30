#!/usr/bin/env node
/** Whole-page composition candidate audit. No visible copy, screenshots, or form values exported. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {auditInformationNecessity} from './audit_information_necessity.mjs';
import {auditRegionalComposition} from './audit_regional_composition.mjs';

export async function auditPageComposition(page,{selector='body'}={}){
 const report=await page.evaluate(selector=>{
  const root=document.querySelector(selector),candidates=[];
  if(!root)return {verification:'NOT_VERIFIED',status:'NOT_AUDITED',coverage:{rootFound:false},candidates};
  const style=e=>getComputedStyle(e),rect=e=>e.getBoundingClientRect(),px=v=>parseFloat(v)||0;
  const shown=e=>{const s=style(e),r=rect(e);return !e.closest('[hidden],[inert],[aria-hidden="true"]')&&s.display!=='none'&&s.visibility==='visible'&&Number(s.opacity)>0&&r.width>0&&r.height>0&&e.checkVisibility?.({checkOpacity:true,checkVisibilityCSS:true})!==false};
  const loc=e=>{if(e.id&&document.querySelectorAll('#'+CSS.escape(e.id)).length===1)return '#'+CSS.escape(e.id);
   const a=[];for(let n=e;n&&n!==root&&n.parentElement;n=n.parentElement)a.unshift(n.localName+':nth-child('+([...n.parentElement.children].indexOf(n)+1)+')');return a.join(' > ')||selector};
  const add=(code,els,detail,metrics={})=>{const paths=[...new Set(els.map(loc))].sort();if(!candidates.some(c=>c.code===code&&JSON.stringify(c.paths)===JSON.stringify(paths)))candidates.push({code,paths,detail,metrics})};
  const rounded=e=>{const s=style(e),r=rect(e),v=['borderTopLeftRadius','borderTopRightRadius','borderBottomLeftRadius','borderBottomRightRadius'].map(k=>{const x=s[k].split(' ')[0];return x.endsWith('%')?px(x)*r.width/100:px(x)});return Math.min(r.height/2,r.width/2,...v)};
  const painted=e=>{const s=style(e);return s.backgroundColor!=='transparent'&&s.backgroundColor!=='rgba(0, 0, 0, 0)'||['Top','Right','Bottom','Left'].some(k=>px(s['border'+k+'Width'])>=.75&&s['border'+k+'Style']!=='none')||s.boxShadow!=='none'};
  const query=q=>[...root.querySelectorAll(q)].filter(shown);
  const controls=query('button,[role="button"],input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]),select,[role="combobox"]').filter(e=>{const r=rect(e);return r.width>=24&&r.height>=18&&!e.closest('[role="listbox"],[role="menu"]')});
  const actions=controls.filter(e=>e.matches('button,[role="button"],input[type="submit"],input[type="button"],input[type="reset"]')&&!e.matches('[role="combobox"],[aria-haspopup="listbox"]'));
  const fields=controls.filter(e=>!actions.includes(e));
  const pill=e=>rounded(e)>=rect(e).height*.43&&rect(e).width>=rect(e).height*1.1;
  const textBounds=e=>{const range=document.createRange();range.selectNodeContents(e);const r=range.getBoundingClientRect();return r.width&&r.height?r:null};
  for(const e of actions){
   const r=rect(e),s=style(e),t=textBounds(e),label=(e.textContent||'').trim();
   if(!t||!label||Array.from(label).length>16||!painted(e))continue;
   const ratio=r.height/Math.max(t.height,px(s.fontSize),1);
   if(r.height>=38&&ratio>=2.2&&(pill(e)||r.width/r.height<1.8))
    add('ACTION_PROPORTION_REVIEW',[e],'Short text action has a tall capsule or near-square silhouette; compare real label, padding, target size and neighboring controls.',{height:Math.round(r.height),textHeight:Math.round(t.height),width:Math.round(r.width),pill:pill(e)});
  }
  const semanticPills=controls.filter(e=>pill(e)&&painted(e));
  const navPills=query('nav,[role="navigation"],[role="tablist"],[role="tab"],nav a').filter(e=>pill(e)&&painted(e));
  const badges=query('[class*="badge" i],[class*="chip" i],[data-mf-badge]').filter(e=>pill(e)&&painted(e));
  const shapes=[...new Set([...semanticPills,...navPills,...badges])];
  if(shapes.length>=4&&[semanticPills.length>0,navPills.length>0,badges.length>0].filter(Boolean).length>=2)
   add('CROSS_ROLE_PILL_SATURATION_REVIEW',shapes,'Capsule shape spans multiple roles; verify coherent shape tokens and intentional product-wide use.',{controls:semanticPills.length,navigation:navPills.length,badges:badges.length});
  const main=root.matches('main,[role="main"]')?root:root.querySelector('main,[role="main"]');
  const area=main&&shown(main)?main:root,ar=rect(area);
  // Compare major normal-flow regions, not deliberately padded text within cards.
  // Descend through full-width wrappers only; inspect the inner shell/header separately.
  const regions=[];
  function walk(parent,depth=0){
   if(depth>3)return;
   for(const e of parent.children){
    if(!shown(e)||!['static','relative','sticky'].includes(style(e).position))continue;
    if(e.matches('script,style,svg,canvas,dialog,footer'))continue;
    const r=rect(e),s=style(e);
    if(r.width<ar.width*.55||r.height<18)continue;
    const semantic=e.matches('header,nav,section,article,[role="tablist"],[role="toolbar"],h1,h2,h3,[data-mf-page-region]');
    const wideChildren=[...e.children].filter(n=>shown(n)&&rect(n).width>=ar.width*.55);
    if(semantic||painted(e)||wideChildren.length===0)regions.push(e);
    else walk(e,depth+1);
   }
  }
  walk(area);
  const major=regions.filter(e=>rect(e).width>=ar.width*.68);
  for(let i=0;i<major.length;i++)for(let j=i+1;j<major.length;j++){
   const a=major[i],b=major[j],x=rect(a),y=rect(b);
   if(a.contains(b)||b.contains(a)||Math.min(x.bottom,y.bottom)-Math.max(x.top,y.top)>4)continue;
   const dl=Math.abs(x.left-y.left),dr=Math.abs(x.right-y.right);
   // Small but conspicuous near-alignments; do not demand full-bleed and contained regions match.
   const limit=Math.min(48,ar.width*.055);
   if((dl>=6&&dl<=limit)||(dr>=6&&dr<=limit))
    add('PAGE_REGION_EDGE_DRIFT_REVIEW',[a,b],'Major stacked regions nearly align but use different edges; inspect page container, shell/header tracks and deliberate inset.',{leftDelta:Math.round(dl),rightDelta:Math.round(dr)});
  }
  const shellNav=query('header nav,body > nav,[role="banner"] nav,nav[aria-label]').filter(e=>!area.contains(e)&&rect(e).width>=ar.width*.55);
  for(const n of shellNav){const nr=rect(n);if(Math.abs(nr.left-ar.left)>8||Math.abs(nr.right-ar.right)>8)
   add('SHELL_CONTENT_ALIGNMENT_REVIEW',[n,area],'Global navigation and main use different horizontal extents; review full-page alignment rather than force matching widths.',{leftDelta:Math.round(nr.left-ar.left),rightDelta:Math.round(nr.right-ar.right)})}
  const framed=query('section,article,div,aside').filter(e=>{const r=rect(e);return r.width>=120&&r.height>=120&&painted(e)&&(!e.closest('[role="listbox"],[role="menu"]'))});
  const usefulBottom=e=>{const r=rect(e),nodes=[...e.querySelectorAll('h1,h2,h3,h4,p,li,button,input,select,table,img,canvas,svg,[role="listitem"],[role="button"]')].filter(shown).map(rect).filter(x=>x.top>=r.top-2&&x.bottom<=r.bottom+2);
   if(!nodes.length)return null;return Math.max(...nodes.map(x=>x.bottom))};
  for(const e of framed){
   const r=rect(e),bottom=usefulBottom(e),s=style(e);
   if(bottom===null||/(auto|scroll)/.test(s.overflowY)&&e.scrollHeight>e.clientHeight+4)continue;
   const unused=r.bottom-bottom-px(s.paddingBottom)-px(s.borderBottomWidth);
   if(unused>=90&&unused/r.height>=.28){
    const peers=[...(e.parentElement?.children||[])].filter(n=>n!==e&&shown(n)&&painted(n)&&Math.abs(rect(n).top-r.top)<=4&&Math.abs(rect(n).height-r.height)<=5&&Math.min(rect(n).right,r.right)-Math.max(rect(n).left,r.left)<=2);
    if(peers.length)add('STRETCHED_PEER_SURFACE_REVIEW',[e,...peers],'Equal-height side-by-side surfaces contain substantial unused space; review master/detail, sticky/scroll behavior and content-driven height.',{unusedBottom:Math.round(unused),height:Math.round(r.height)});
   }
  }
  // Exact normalized short duplicate labels across visible headings/tabs; semantic review only.
  const titles=query('h1,h2,h3,h4,[role="heading"],[role="tab"],[aria-current="page"]');
  const norm=t=>t.trim().replace(/\s+/g,' ').toLowerCase();
  for(let i=0;i<titles.length;i++)for(let j=i+1;j<titles.length;j++){
   const a=titles[i],b=titles[j],t=norm(a.textContent||'');
   if(t.length>=2&&t.length<=100&&t===norm(b.textContent||'')&&!a.contains(b)&&!b.contains(a))
    add('REPEATED_TITLE_ROLE_REVIEW',[a,b],'Repeated navigation/heading label: verify distinct orientation purpose and avoid redundant header sections.');
  }
  const leaves=query('p,span,small,code,dd,td,div').filter(e=>e.children.length===0&&!e.closest('pre,textarea,input,[contenteditable="true"]'));
  const technical=/^(?:[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*){1,5}|[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})$/i;
  for(const e of leaves)if(technical.test((e.textContent||'').trim()))add('INTERNAL_IDENTIFIER_AUDIENCE_REVIEW',[e],'Machine-shaped identifier: verify audience/task relevance; keep necessary technical references and underlying data.');
  return {verification:'NOT_VERIFIED',status:candidates.length?'REVIEW_REQUIRED':'NO_CANDIDATES_OBSERVED',coverage:{rootFound:true,controls:controls.length,fields:fields.length,regions:major.length,surfaces:framed.length,headings:titles.length},candidates,scope:'Whole-page heuristic review; visual design intent, source ownership, real data and screenshot judgment still required.'};
 },selector);
 if(report.status==='NOT_AUDITED')return report;
 const information=await auditInformationNecessity(page,{selector});
 report.informationNecessity=information.coverage;
 report.candidates.push(...information.candidates);
 const regional=await auditRegionalComposition(page,{selector});
 report.regionalComposition=regional.coverage;
 report.candidates.push(...regional.candidates);
 report.status=!information.rootFound||!regional.rootFound?'NOT_AUDITED':report.candidates.length?'REVIEW_REQUIRED':'NO_CANDIDATES_OBSERVED';
 return report;
}
async function cli(){
 const args=process.argv.slice(2),opts={};for(let i=0;i<args.length;i+=2)opts[args[i].slice(2)]=args[i+1];
 if(!opts.url)throw Error('Usage: --url URL [--selector body] [--out report.json]');
 const {chromium}=await import('playwright'),browser=await chromium.launch({headless:true});
 try{const page=await browser.newPage();await page.goto(opts.url,{waitUntil:'domcontentloaded'});const report=await auditPageComposition(page,{selector:opts.selector||'body'});if(opts.out)fs.writeFileSync(path.resolve(opts.out),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));process.exitCode=report.status==='NOT_AUDITED'?2:report.candidates.length?1:0}finally{await browser.close()}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))cli().catch(e=>{console.error(e);process.exitCode=2});
