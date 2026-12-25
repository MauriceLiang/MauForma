#!/usr/bin/env node
/** Check the protected part of a photograph against its actual crop and declared foreground.
 *  node verification/tools/audit_image_framing.mjs --url http://localhost:8000/ \
 *    --image '#hero img' --region .3,.1,.25,.4 --avoid 'nav,h1' --width 390 --height 844
 *  Region is x,y,width,height as fractions of the selected source. Recheck it for art-directed variants.
 */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseArgs} from 'node:util';

export async function auditImageFraming(page,{image,region,avoid}={}){
  if(typeof image!=='string'||!image.trim()||!Array.isArray(region)||region.length!==4||
     !region.every(Number.isFinite)||region.some(v=>v<0)||!region[2]||!region[3]||
     region[0]+region[2]>1||region[1]+region[3]>1||
     (avoid!==undefined&&(typeof avoid!=='string'||!avoid.trim())))
    throw Error('Expected one image selector, a normalized [x,y,width,height] region and optional foreground selector');
  return page.evaluate(async({image,region,avoid})=>{
    const report={verification:'NOT_VERIFIED',image,region,avoid,candidates:[],
      viewport:[innerWidth,innerHeight],
      scope:'Rectangular image crop and declared foreground bounds only. Inspect stacking, masks, actual pixels and subject choice separately.'};
    const skip=reason=>({...report,status:'NOT_AUDITED',reason});
    const images=document.querySelectorAll(image);
    if(images.length!==1||!(images[0] instanceof HTMLImageElement))return skip('Expected one img');
    const img=images[0];
    await document.fonts.ready;
    if(!img.complete)return skip('Image still loading');
    try{await img.decode()}catch{return skip('Image did not decode')}
    if(!img.isConnected||!img.naturalWidth||!img.naturalHeight)return skip('Image changed or unavailable');
    const style=getComputedStyle(img);
    const rect=img.getBoundingClientRect();
    if(style.visibility!=='visible'||!rect.width||!rect.height)return skip('Image is hidden');
    const offset=side=>parseFloat(style['border'+side+'Width'])+parseFloat(style['padding'+side]);
    const x=rect.left+offset('Left'),y=rect.top+offset('Top');
    const w=rect.width-offset('Right')-offset('Left'),h=rect.height-offset('Bottom')-offset('Top');
    if(w<=0||h<=0)return skip('Empty image content box');
    const clip={left:x,top:y,right:x+w,bottom:y+h};
    for(let el=img;el;el=el.parentElement){
      const css=getComputedStyle(el);
      if(+css.opacity===0)return skip('Transparent image or ancestor');
      if(css.transform!=='none'||css.rotate!=='none'||css.scale!=='none'||parseFloat(css.zoom)!==1)
        return skip('Transformed coordinate system');
      if(el===img||el===document.documentElement)continue;
      const bounds=el.getBoundingClientRect();
      if(css.overflowX!=='visible'){
        clip.left=Math.max(clip.left,bounds.left+el.clientLeft);
        clip.right=Math.min(clip.right,bounds.left+el.clientLeft+el.clientWidth);
      }
      if(css.overflowY!=='visible'){
        clip.top=Math.max(clip.top,bounds.top+el.clientTop);
        clip.bottom=Math.min(clip.bottom,bounds.top+el.clientTop+el.clientHeight);
      }
    }
    const fit=style.objectFit,position=style.objectPosition.split(/\s+/);
    if(position.length!==2||!position.every(t=>/^-?[\d.]+(%|px)$/.test(t)))
      return skip('Unsupported object-position');
    const contain=Math.min(w/img.naturalWidth,h/img.naturalHeight);
    const scale={cover:Math.max(w/img.naturalWidth,h/img.naturalHeight),contain,none:1,'scale-down':Math.min(1,contain)};
    if(fit!=='fill'&&!Number.isFinite(scale[fit]))return skip('Unsupported object-fit');
    const width=fit==='fill'?w:img.naturalWidth*scale[fit];
    const height=fit==='fill'?h:img.naturalHeight*scale[fit];
    // Percentage positions apply to the free space, negative for a cover crop.
    const shift=(token,space)=>parseFloat(token)*(token.endsWith('%')?space/100:1);
    const left=x+shift(position[0],w-width)+region[0]*width;
    const top=y+shift(position[1],h-height)+region[1]*height;
    const right=left+region[2]*width,bottom=top+region[3]*height;
    const subject={left,top,right,bottom};
    Object.assign(report,{fit,position,sourceSize:[img.naturalWidth,img.naturalHeight],clip,subject});
    const common=b=>Math.max(0,Math.min(right,b.right)-Math.max(left,b.left))*
      Math.max(0,Math.min(bottom,b.bottom)-Math.max(top,b.top));
    const visible=common(clip)/((right-left)*(bottom-top));
    report.visibleFraction=visible;
    if(visible<1-1e-6)report.candidates.push({code:'SUBJECT_CROPPED',visibleFraction:visible});
    if(avoid){
      const foreground=document.querySelectorAll(avoid);
      if(!foreground.length)return skip('No matching foreground elements');
      report.foregroundCount=0;
      for(const [index,el] of foreground.entries()){
        if(el.contains(img))return skip('Choose foreground elements outside the image ancestry');
        if(!el.checkVisibility({opacityProperty:true,visibilityProperty:true}))continue;
        report.foregroundCount++;
        if([...el.getClientRects()].some(r=>common(r)>0))
          report.candidates.push({code:'SUBJECT_FOREGROUND_INTERSECTION',index,tag:el.localName});
      }
    }
    return {...report,status:report.candidates.length?'REVIEW_REQUIRED':'NO_CANDIDATES_OBSERVED'};
  },{image,region,avoid});
}

async function cli(){
  const {values:o}=parseArgs({options:Object.fromEntries(
    ['url','width','height','font','image','region','avoid','screenshot','out'].map(k=>[k,{type:'string'}]))});
  if(!o.url||!o.region)throw Error('Use --url URL --image SELECTOR --region x,y,width,height [--avoid SELECTOR]');
  const {chromium}=await import('playwright');
  const browser=await chromium.launch();
  try{
    const page=await browser.newPage({viewport:{width:Number(o.width||1280),height:Number(o.height||900)},reducedMotion:'reduce'});
    await page.goto(o.url);
    if(o.font)await page.evaluate(size=>document.documentElement.style.fontSize=size+'%',Number(o.font));
    const region=o.region.split(',').map(v=>v.trim()?Number(v):NaN);
    const report=await auditImageFraming(page,{image:o.image,region,avoid:o.avoid});
    if(o.screenshot)await page.screenshot({path:o.screenshot,fullPage:true});
    const output=JSON.stringify(report,null,2);
    if(o.out)fs.writeFileSync(o.out,output+'\n');
    console.log(output);
    process.exitCode=report.status==='NOT_AUDITED'?2:report.candidates.length?1:0;
  }finally{await browser.close()}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))
  cli().catch(error=>{console.error(error);process.exitCode=2});
