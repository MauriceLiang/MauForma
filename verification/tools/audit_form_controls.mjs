#!/usr/bin/env node
/** Unannotated form-row geometry and selection review. No screenshots or user values collected. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {auditControlConsistency} from './audit_control_consistency.mjs';

export async function auditFormControls(page,{selector='body'}={}){
 const inventory=await auditControlConsistency(page,{selector});
 const layout=await page.evaluate(selector=>{
  const root=document.querySelector(selector);
  if(!root)return {coverage:{controls:0,pairs:0,rootFound:false},candidates:[]};
  const style=e=>getComputedStyle(e),rect=e=>e.getBoundingClientRect();
  const visible=e=>{const s=style(e),r=rect(e);return !e.closest('[hidden],[inert],[aria-hidden="true"]')&&s.display!=='none'&&s.visibility==='visible'&&Number(s.opacity)>0&&r.width>0&&r.height>0&&e.checkVisibility?.({checkOpacity:true,checkVisibilityCSS:true})!==false};
  const loc=e=>{if(e.id&&document.querySelectorAll('#'+CSS.escape(e.id)).length===1)return '#'+CSS.escape(e.id);
   const a=[];for(let n=e;n&&n!==root&&n.parentElement;n=n.parentElement)a.unshift(n.localName+':nth-child('+([...n.parentElement.children].indexOf(n)+1)+')');return a.join(' > ')||selector};
  const role=e=>e.matches('select,[role="combobox"],button[aria-haspopup="listbox"]')?'selection':e.matches('button,[role="button"],input[type="submit"],input[type="reset"]')?'action':'field';
  const nodes=[...root.querySelectorAll('input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]):not([type="range"]):not([type="color"]):not([type="file"]):not([type="image"]),select,[role="combobox"],button,[role="button"]')].filter(visible);
  const controls=nodes.filter(e=>!nodes.some(n=>n!==e&&n.contains(e)&&role(n)==='selection')).filter(e=>role(e)!=='action'||(rect(e).width>=32&&((e.textContent||e.value||'').trim()||e.matches('input[type="submit"]'))));
  const group=e=>e.closest('form,fieldset,[role="toolbar"],[role="search"],[data-mf-control-group]');
  const common=(a,b)=>{for(let p=a.parentElement;p&&root.contains(p);p=p.parentElement)if(p.contains(b))return p;return null};
  const label=e=>{
   const labelled=e.getAttribute('aria-labelledby');
   const possible=[...(e.labels||[]),...(labelled?labelled.split(/\s+/).map(id=>document.getElementById(id)):[])].filter(Boolean);
   const own=e.closest('label');if(own)possible.push(own);
   return possible.find(n=>n!==e&&!n.contains(e)&&visible(n)&&rect(n).bottom<=rect(e).top+3)||null;
  };
  const candidates=[],pairs=[];
  const add=(code,els,detail,metrics={})=>candidates.push({code,paths:els.map(loc).sort(),detail,metrics});
  // A visually hidden semantic input can back a fully themed control.
  // Forced colors deliberately restore platform rendering for some widgets.
  const paintInputs=[...root.querySelectorAll('input[type="radio"],input[type="checkbox"],input[type="range"]')]
   .filter(e=>visible(e)&&rect(e).width>3&&rect(e).height>3&&style(e).clipPath==='none'&&style(e).clip==='auto');
  if(!matchMedia('(forced-colors: active)').matches){
   for(const e of paintInputs){
    if(style(e).appearance!=='none')add('PLATFORM_CONTROL_PAINT_REVIEW',[e],
      'Inspect the visible '+e.type+' at rest, active and keyboard focus. Check shared component ownership and platform paint before changing semantics.');
   }
  }
  // Compare only explicitly equivalent variants. Different hierarchies or
  // sizes should not be coerced into a single button style.
  const variants=new Map();
  for(const e of root.querySelectorAll('[data-mf-variant]')){
   const variant=e.dataset.mfVariant.trim();
   if(!variant||!visible(e))continue;
   if(!variants.has(variant))variants.set(variant,[]);
   variants.get(variant).push(e);
  }
  for(const peers of variants.values()){
   const shape=e=>{
    const s=style(e);
    return [s.fontFamily,s.fontSize,s.fontWeight,s.borderRadius,s.paddingInlineStart,s.paddingInlineEnd,
            s.minHeight,Math.round(rect(e).height)].join('|');
   };
   if(new Set(peers.map(shape)).size>1)add('SHARED_VARIANT_DRIFT_REVIEW',peers,
     'Same declared variant differs in metrics. Compare wrapping, density, actual source and tokens across groups.');
  }
  for(let i=0;i<controls.length;i++)for(let j=i+1;j<controls.length;j++){
   const a=controls[i],b=controls[j],ar=rect(a),br=rect(b),ra=role(a),rb=role(b);
   if(ra==='action'&&rb==='action'||a.contains(b)||b.contains(a))continue;
   const p=common(a,b),ga=group(a),gb=group(b);
   if(!p||((ga||gb)&&ga!==gb))continue;
   // Semantic groups OR local shared grid/flex; no page-wide cross-panel comparison.
   if(!ga&&(p===root||!/(grid|flex)/.test(style(p).display)))continue;
   const x=Math.min(ar.right,br.right)-Math.max(ar.left,br.left),y=Math.min(ar.bottom,br.bottom)-Math.max(ar.top,br.top);
   if(x>2||y<Math.min(ar.height,br.height)*.55)continue;
   if(Math.max(ar.left,br.left)-Math.min(ar.right,br.right)>Math.max(80,Math.min(ar.width,br.width)))continue;
   const height=Math.abs(ar.height-br.height),top=Math.abs(ar.top-br.top),bottom=Math.abs(ar.bottom-br.bottom);
   const metrics={heightDelta:+height.toFixed(1),topDelta:+top.toFixed(1),bottomDelta:+bottom.toFixed(1)};
   pairs.push({paths:[loc(a),loc(b)],...metrics});
   if(height>Math.max(4,Math.min(ar.height,br.height)*.15))add('FORM_CONTROL_HEIGHT_DRIFT',[a,b],'Co-row control heights differ; compare shared size variants and intended role.',metrics);
   if(top>4||bottom>4)add('FORM_CONTROL_ALIGNMENT_DRIFT',[a,b],'Co-row controls do not share top/bottom alignment; inspect baseline and field layout.',metrics);
   const la=label(a),lb=label(b);
   if(la&&lb&&Math.abs(rect(la).top-rect(lb).top)>4)add('FORM_LABEL_ALIGNMENT_DRIFT',[a,b],'Associated labels above same-row controls start at different heights.',{labelTopDelta:+Math.abs(rect(la).top-rect(lb).top).toFixed(1)});
   const radii=e=>['borderTopLeftRadius','borderTopRightRadius','borderBottomLeftRadius','borderBottomRightRadius'].map(k=>Math.min(parseFloat(style(e)[k])||0,rect(e).height/2));
   const av=radii(a),bv=radii(b),delta=Math.max(...av.map((v,k)=>Math.abs(v-bv[k])));
   if(delta>Math.max(5,Math.min(ar.height,br.height)*.17))add('FORM_CONTROL_RADIUS_DRIFT',[a,b],'Co-row control corner treatments differ; compare semantic variants and approved design tokens.',{radiusDelta:+delta.toFixed(1)});
  }
  for(const e of controls.filter(e=>role(e)==='selection')){
   const s=style(e),r=rect(e),available=r.width-(parseFloat(s.paddingLeft)||0)-(parseFloat(s.paddingRight)||0)-(parseFloat(s.borderLeftWidth)||0)-(parseFloat(s.borderRightWidth)||0);
   // Native menu chrome consumes space; this is a conservative candidate, not a fixed width rule.
   const displayed=e.matches('select')?(e.selectedOptions[0]?.textContent||''):(e.textContent||'');
   const ctx=document.createElement('canvas').getContext('2d');
   if(ctx){ctx.font=[s.fontWeight,s.fontSize,s.fontFamily].join(' ');const needed=ctx.measureText(displayed.trim()).width+(e.matches('select')?20:0);
    if(displayed.trim()&&needed>available+4)add('FORM_SELECTION_SPACE_REVIEW',[e],'Selection label may not fit available inline space; inspect long options and responsive reflow.',{available:+available.toFixed(1),needed:+needed.toFixed(1)})}
   if(e.getAttribute('aria-expanded')==='true'){
    const ids=(e.getAttribute('aria-controls')||e.getAttribute('aria-owns')||'').split(/\s+/).filter(Boolean);
    const popup=ids.map(id=>document.getElementById(id)).find(n=>n&&visible(n));
    if(!popup)add('OPEN_SELECTION_POPUP_REVIEW',[e],'Expanded selection has no visible linked popup; inspect actual portal, linkage and keyboard behavior.');
    else {const pr=rect(popup);if(pr.left< -2||pr.right>document.documentElement.clientWidth+2)add('OPEN_SELECTION_POPUP_BOUNDS',[e],'Linked expanded popup exceeds viewport width; inspect placement and scrolling.')}
   }
  }
  return {coverage:{controls:controls.length,paintInputs:paintInputs.length,variantGroups:variants.size,pairs:pairs.length,rootFound:true},candidates,pairs};
 },selector);
 const candidates=[...layout.candidates];
 for(const c of inventory.controls.filter(c=>c.implementation==='native_select'))
  candidates.push({code:'NATIVE_POPUP_EVIDENCE_REQUIRED',paths:[c.path],detail:'Native select popup may be OS-owned. Verify on actual target platform or migrate to accessible project component.'});
 if(inventory.candidates.some(c=>c.code==='MIXED_SELECTION_SOURCES'))candidates.push({code:'MIXED_SELECTION_OWNERSHIP_REVIEW',paths:inventory.controls.map(c=>c.path).sort(),detail:'Mixed selection implementations; resolve ownership and compare actual closed/open behavior.'});
 return {verification:'NOT_VERIFIED',status:!layout.coverage.rootFound?'NOT_AUDITED':candidates.length?'REVIEW_REQUIRED':'NO_CANDIDATES_OBSERVED',coverage:layout.coverage,candidates,pairs:layout.pairs||[],selectionInventory:inventory.counts,selectionControls:inventory.controls.map(({path,implementation})=>({path,implementation})),scope:'Geometry and ownership candidates only; actual platform popup, semantics, interaction and screenshots require review.'};
}
async function main(){
 const args=process.argv.slice(2),opts={};for(let i=0;i<args.length;i+=2)opts[args[i].slice(2)]=args[i+1];
 if(!opts.url)throw Error('Usage: --url URL [--selector body] [--out report.json]');
 const {chromium}=await import('playwright'),browser=await chromium.launch({headless:true});
 try{const page=await browser.newPage();await page.goto(opts.url,{waitUntil:'domcontentloaded'});const result=await auditFormControls(page,{selector:opts.selector||'body'});if(opts.out)fs.writeFileSync(path.resolve(opts.out),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));process.exitCode=result.status==='NOT_AUDITED'?2:result.candidates.length?1:0}finally{await browser.close()}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))main().catch(e=>{console.error(e);process.exitCode=2});
