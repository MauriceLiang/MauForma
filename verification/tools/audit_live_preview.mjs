/**
 * Check the simultaneous visibility of a live control and its result in the
 * current viewport. The caller performs the interaction first, without
 * scrolling the preview back into view. No action or page mutation here.
 */
export async function auditLivePreview(page,{control,result}){
  if(![control,result].every(s=>typeof s==='string'&&s.trim())||control===result)
    throw Error('Choose distinct control and result selectors');
  return page.evaluate(({control,result})=>{
    const candidates=[],regions={};
    const report={verification:'NOT_VERIFIED',regions,candidates,
      scope:'Viewport and clipping geometry only. Inspect actual pixels, stacking, result accuracy and timing separately.'};
    const viewport=window.visualViewport;
    const x=viewport?.offsetLeft||0,y=viewport?.offsetTop||0;
    const right=x+(viewport?.width||innerWidth),bottom=y+(viewport?.height||innerHeight);
    for(const [role,selector] of Object.entries({control,result})){
      const nodes=document.querySelectorAll(selector);
      if(nodes.length!==1)return {...report,status:'NOT_AUDITED',reason:'Expected one '+role};
      const node=nodes[0],rect=node.getBoundingClientRect();
      let l=Math.max(x,rect.left),r=Math.min(right,rect.right);
      let t=Math.max(y,rect.top),b=Math.min(bottom,rect.bottom);
      for(let p=node.parentElement;p&&p!==document.documentElement;p=p.parentElement){
        const css=getComputedStyle(p),box=p.getBoundingClientRect();
        if(css.overflowX!=='visible'){
          l=Math.max(l,box.left+p.clientLeft);
          r=Math.min(r,box.left+p.clientLeft+p.clientWidth);
        }
        if(css.overflowY!=='visible'){
          t=Math.max(t,box.top+p.clientTop);
          b=Math.min(b,box.top+p.clientTop+p.clientHeight);
        }
      }
      const visible=node.checkVisibility({opacityProperty:true,visibilityProperty:true});
      const area=rect.width*rect.height;
      const fraction=area&&visible?Math.max(0,r-l)*Math.max(0,b-t)/area:0;
      regions[role]={selector,visibleFraction:fraction,width:rect.width,height:rect.height};
      if(fraction<.999)candidates.push({code:fraction?'REGION_CLIPPED':'REGION_HIDDEN',role});
    }
    return {...report,status:candidates.length?'REVIEW_REQUIRED':'NO_CANDIDATES_OBSERVED'};
  },{control,result});
}
