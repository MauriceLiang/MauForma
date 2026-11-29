#!/usr/bin/env node
/** Gate S0: unannotated rendered-surface triage. A clean scan is not visual proof. */
import path from 'node:path';
import {fileURLToPath} from 'node:url';

export async function auditSurfaceEdges(page, {selector='body'}={}) {
 return page.evaluate(selector=>{
  const root=document.querySelector(selector);
  const issues=[];
  if(!root)return {passed:false,issues:[{code:'S0_NO_ROOT',severity:'error',detail:'Audit root missing'}],coverage:{surfaces:0}};
  const px=v=>parseFloat(v)||0;
  const visibleColor=v=>!!v&&v!=='transparent'&&!/rgba\([^)]*,\s*0(?:\.0+)?\s*\)$/.test(v);
  const style=(e,p)=>getComputedStyle(e,p);
  const rect=e=>e.getBoundingClientRect();
  const visible=(e,s=style(e))=>{const r=rect(e);return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility==='visible'&&Number(s.opacity)>0&&e.checkVisibility?.({checkOpacity:true,checkVisibilityCSS:true})!==false};
  const label=e=>{const parts=[];for(let n=e;n&&n!==root&&n.parentElement;n=n.parentElement){if(n.id){parts.unshift('#'+CSS.escape(n.id));break}parts.unshift(n.localName+':nth-child('+([...n.parentElement.children].indexOf(n)+1)+')')}return parts.join(' > ')||selector};
  const splitLayers=value=>{let level=0,start=0,out=[];for(let i=0;i<value.length;i++){if(value[i]==='(')level++;else if(value[i]===')')level--;else if(value[i]===','&&level===0){out.push(value.slice(start,i));start=i+1}}out.push(value.slice(start));return out};
  const painted=s=>visibleColor(s.backgroundColor)||s.backgroundImage!=='none'||['Left','Right','Top','Bottom'].some(k=>px(s['border'+k+'Width'])>0&&visibleColor(s['border'+k+'Color']));
  const candidates=[root,...root.querySelectorAll('*')].filter(e=>{
   if(!(e instanceof HTMLElement)||/^(HTML|BODY|INPUT|SELECT|TEXTAREA|IMG|VIDEO|CANVAS)$/.test(e.tagName)||!visible(e))return false;
   const s=style(e),r=rect(e);
   return r.width>=64&&r.height>=24&&r.width>=r.height*.65&&
     (painted(s)||s.boxShadow!=='none')&&
     (px(s.borderTopLeftRadius)>0||px(s.borderTopRightRadius)>0||px(s.borderBottomLeftRadius)>0||px(s.borderBottomRightRadius)>0||
      /(?:card|panel|surface|tile)/i.test(typeof e.className==='string'?e.className:'')||e.matches('article,section,[role=button],button,[aria-selected],[aria-current],[aria-pressed]'));
  });
  for(const e of candidates){
   const s=style(e),r=rect(e),surface=label(e);
   const add=(code,detail,severity='error')=>{if(!issues.some(x=>x.code===code&&x.surface===surface&&x.detail===detail))issues.push({code,severity,surface,detail})};
   for(const side of ['Left','Right']){
    const w=px(s['border'+side+'Width']),other=['Top','Bottom',side==='Left'?'Right':'Left'].map(k=>px(s['border'+k+'Width']));
    if(w>=2&&w-Math.max(...other)>=1&&visibleColor(s['border'+side+'Color'])&&s['border'+side+'Style']!=='none')
     add('S0_ATTACHED_BORDER',side+' border '+w+'px versus '+other.join('/')+'px; inspect attached stripe');
   }
   for(const shadow of splitLayers(s.boxShadow||'')){
    if(!/\binset\b/.test(shadow))continue;
    const lengths=[...shadow.replace(/(?:rgba?|hsla?|color|oklch|lab)\([^)]*\)/gi,'').matchAll(/(-?[\d.]+)px/g)].map(m=>Number(m[1]));
    const [x=0,y=0,blur=0,spread=0]=lengths;
    if(Math.abs(x)>=2&&Math.abs(y)<=1&&blur<=1&&Math.abs(spread)<=1)add('S0_INSET_STRIPE','Horizontal inset shadow: '+shadow.trim());
   }
   if(s.borderImageSource!=='none'||(s.maskImage&&s.maskImage!=='none')||(s.clipPath&&s.clipPath!=='none'))
    add('S0_EDGE_PAINT_REVIEW','Border image, mask or clip path requires visual edge inspection','warning');
   if(/(?:linear|repeating-linear)-gradient/i.test(s.backgroundImage)){
    const horizontal=/(?:to (?:left|right)|(?:90|270)deg)/i.test(s.backgroundImage);
    if(horizontal&&/(?:\b[1-9](?:\.\d+)?px\b|\b(?:[1-9]|9[0-9])%)/.test(s.backgroundImage))
     add('S0_GRADIENT_EDGE_REVIEW','Horizontal gradient has near-edge stops; inspect actual paint','warning');
   }
   const thin=(w,h)=>w>=1&&w<=Math.min(24,r.width*.22)&&h>=Math.min(16,r.height*.30)&&h>=w*1.5;
   for(const pseudo of ['::before','::after']){
    const p=style(e,pseudo);
    if(p.display==='none'||['none','normal'].includes(p.content)||!['absolute','fixed'].includes(p.position)||Number(p.opacity)===0||p.visibility==='hidden'||!painted(p))continue;
    const w=px(p.width),h=p.height==='auto'&&p.top!=='auto'&&p.bottom!=='auto'?r.height-px(p.top)-px(p.bottom):px(p.height);
    if(thin(w,h)&&((p.left!=='auto'&&px(p.left)<=1&&px(p.left)+w>=-1)||(p.right!=='auto'&&px(p.right)<=1&&px(p.right)+w>=-1)))
     add('S0_PSEUDO_STRIPE',pseudo+' painted narrow strip at side; inspect visible attachment');
   }
   // Actual child/sibling geometry detects renamed/unnamed overlays and
   // negative margins; no project annotation can waive a touching rail.
   const nearby=[...e.children,...(e.parentElement?[...e.parentElement.children].filter(n=>n!==e):[])];
   for(const n of nearby){
    if(!(n instanceof HTMLElement)||!visible(n))continue;
    const nr=rect(n),ns=style(n);
    if(!thin(nr.width,nr.height)||!painted(ns)||n.textContent.trim())continue;
    const vertical=Math.min(nr.bottom,r.bottom)-Math.max(nr.top,r.top);
    if(vertical<Math.min(nr.height,r.height)*.65)continue;
    if((nr.left<=r.left+1&&nr.right>=r.left-1)||(nr.right>=r.right-1&&nr.left<=r.right+1))
     add('S0_TOUCHING_STRIP','Painted narrow node contacts side: '+label(n));
   }
  }
  return {passed:!issues.some(x=>x.severity==='error'),issues,coverage:{surfaces:candidates.length},scope:'Rendered heuristic candidates; review screenshots, warnings, unscanned states and semantic roles before verification.'};
 },selector);
}
async function cli(){
 const args=process.argv.slice(2),arg=k=>args[args.indexOf(k)+1];
 if(!args.includes('--url'))throw Error('Usage: --url URL [--selector body]');
 const {chromium}=await import('playwright'),browser=await chromium.launch({headless:true});
 try{const page=await browser.newPage();await page.goto(arg('--url'));const result=await auditSurfaceEdges(page,{selector:args.includes('--selector')?arg('--selector'):'body'});console.log(JSON.stringify(result,null,2));process.exitCode=result.passed?0:1}finally{await browser.close()}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))cli().catch(e=>{console.error(e);process.exitCode=2});
