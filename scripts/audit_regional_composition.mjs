/** Inspect local composition without requiring project annotations. All findings are review candidates. */
export async function auditRegionalComposition(page,{selector='body'}={}){
 return page.evaluate(selector=>{
  const root=document.querySelector(selector);
  if(!root)return {rootFound:false,candidates:[],coverage:{regions:0}};
  const style=e=>getComputedStyle(e),rect=e=>e.getBoundingClientRect(),px=v=>parseFloat(v)||0;
  const shown=e=>{const r=rect(e),s=style(e);return r.width>2&&r.height>0&&!e.closest('[hidden],[inert],[aria-hidden="true"]')&&s.visibility==='visible'&&s.display!=='none'&&Number(s.opacity)>0&&e.checkVisibility?.({checkOpacity:true,checkVisibilityCSS:true})!==false};
  const loc=e=>{if(e.id&&document.querySelectorAll('#'+CSS.escape(e.id)).length===1)return '#'+CSS.escape(e.id);
   const a=[];for(let n=e;n&&n!==document.body&&n.parentElement;n=n.parentElement)a.unshift(n.localName+':nth-child('+([...n.parentElement.children].indexOf(n)+1)+')');return 'body'+(a.length?' > '+a.join(' > '):'')};
  const candidates=[];
  const add=(code,els,detail,metrics={})=>{const paths=[...new Set(els.map(loc))].sort();if(!candidates.some(c=>c.code===code&&JSON.stringify(c.paths)===JSON.stringify(paths)))candidates.push({code,paths,detail,metrics})};
  const all=[...root.querySelectorAll('*')].filter(e=>e instanceof HTMLElement&&shown(e));
  const text=e=>(e.innerText||e.textContent||'').trim().normalize('NFKC').replace(/\s+/g,' ');
  const color=v=>!!v&&v!=='transparent'&&!/rgba\([^)]*,\s*0(?:\.0+)?\s*\)$/.test(v);
  const border=(s,side)=>px(s['border'+side+'Width'])>0&&!['none','hidden'].includes(s['border'+side+'Style'])&&color(s['border'+side+'Color']);
  const framed=e=>{const s=style(e);return ['Top','Right','Bottom','Left'].every(side=>border(s,side))};
  const excluded=e=>e.closest('table,[role="grid"],[role="table"],[role="listbox"],[role="menu"],[role="tree"],pre,svg,canvas');
  const surface=e=>{const r=rect(e),s=style(e);return r.width>=100&&r.height>=48&&!excluded(e)&&!e.matches('a,button,input,select,textarea,summary,li,[role="button"],[role="option"],[role="listitem"]')&&e.matches('div,aside,section,article,main,[role="region"],[role="dialog"]')&&(framed(e)||s.boxShadow!=='none'||(color(s.backgroundColor)&&e.parentElement&&s.backgroundColor!==style(e.parentElement).backgroundColor))};
  const surfaces=all.filter(surface);
  if(surface(root))surfaces.unshift(root);
  const semantic=all.filter(e=>e.matches('main,aside,section,article,[role="region"],[role="dialog"],[data-mf-region]')&&rect(e).width>=100&&!excluded(e));
  const regions=[...new Set([root,...semantic,...surfaces])];
  const regionSet=new Set(regions);
  const owner=e=>{for(let n=e.parentElement;n&&root.contains(n);n=n.parentElement)if(regionSet.has(n))return n;return root};
  // Horizontal rules, one-sided CSS borders and common pseudo-element dividers.
  // Exclude tab indicators, control outlines, chart geometry and tabular row rules.
  const lines=[];
  for(const e of all){
   if(excluded(e)||e.closest('nav,[role="tablist"],[role="tab"],button,a,input,select,textarea,summary,[role="button"]'))continue;
   const r=rect(e),s=style(e),p=owner(e),pr=rect(p);
   if(r.width<Math.max(48,pr.width*.45))continue;
   if(e.matches('hr,[role="separator"]:not([aria-orientation="vertical"])')&&r.height<=8){lines.push({e,p,y:r.top+r.height/2,kind:'separator'});continue;}
   if(r.height<=3&&color(s.backgroundColor)){lines.push({e,p,y:r.top+r.height/2,kind:'painted-rule'});continue;}
   if(!border(s,'Left')&&!border(s,'Right')){
    if(border(s,'Top'))lines.push({e,p,y:r.top,kind:'border-top'});
    if(border(s,'Bottom'))lines.push({e,p,y:r.bottom,kind:'border-bottom'});
   }
   for(const pseudo of ['::before','::after']){
    const q=style(e,pseudo);if(q.display==='none'||['none','normal'].includes(q.content)||q.visibility==='hidden'||Number(q.opacity)===0||!['absolute','fixed'].includes(q.position))continue;
    const h=px(q.height),w=px(q.width);
    if(h>3||w<r.width*.45||!(color(q.backgroundColor)||border(q,'Top')||border(q,'Bottom')))continue;
    if(q.top!=='auto'&&px(q.top)<=2&&px(q.top)+h>=-2)lines.push({e,p,y:r.top+px(q.top),kind:pseudo});
    else if(q.bottom!=='auto'&&px(q.bottom)<=2&&px(q.bottom)+h>=-2)lines.push({e,p,y:r.bottom-px(q.bottom),kind:pseudo});
   }
  }
  const lineGroups=new Map();
  for(const l of lines){if(!lineGroups.has(l.p))lineGroups.set(l.p,[]);lineGroups.get(l.p).push(l)}
  for(const [p,group] of lineGroups){
   group.sort((a,b)=>a.y-b.y);
   const unique=[];for(const l of group){const last=unique.at(-1);if(!last||Math.abs(l.y-last.y)>3)unique.push(l);}
   for(let i=1;i<group.length;i++)if(group[i].e!==group[i-1].e&&Math.abs(group[i].y-group[i-1].y)<=3)add('LOCAL_REDUNDANT_BOUNDARY_REVIEW',[group[i-1].e,group[i].e],'Adjacent horizontal edges may describe the same boundary; compare a single edge or spacing.');
   const localFrames=surfaces.filter(n=>n!==p&&owner(n)===p);
   if(unique.length>=3||(unique.length>=2&&localFrames.length&&surfaces.includes(p)))
    add('LOCAL_SEPARATOR_SATURATION_REVIEW',[p,...unique.map(l=>l.e)],'Several horizontal separators within one local region; inspect no-line alternative and combined frame/fill/spacing. Dense collections may need rules.',{distinctRules:unique.length,childSurfaces:localFrames.length});
  }
  for(const e of surfaces){
   const p=owner(e);if(p===e||!surfaces.includes(p))continue;
   // An intervening semantic region can justify a nested frame; leave that to review.
   if(rect(e).width>=rect(p).width*.6&&framed(e)&&(framed(p)||style(p).boxShadow!=='none'))
    add('LOCAL_NESTED_FRAME_REVIEW',[p,e],'Nested wide framed surface: compare open flow, one surface, or a genuine independent state/task boundary.');
  }
  // A card-like visual shell is not the same as an engineering component.
  // Include sibling list items and anchors, background-only and shadow-only frames.
  // Treat collections as candidates even if a media gallery may be intentional.
  const cardLike=e=>{
   const r=rect(e),s=style(e);
   if(!shown(e)||excluded(e)||!e.matches('article,section,div,li,a,[role="listitem"]')||e.closest('nav,[role="navigation"],[role="tablist"],form,fieldset,dialog,[role="dialog"]')||r.width<70||r.height<36)return false;
   const radius=Math.max(...['TopLeft','TopRight','BottomLeft','BottomRight'].map(k=>px(s['border'+k+'Radius'])));
   const padding=px(s.paddingTop)+px(s.paddingBottom)+px(s.paddingLeft)+px(s.paddingRight);
   const fill=color(s.backgroundColor)&&s.backgroundColor!==style(e.parentElement).backgroundColor;
   // Avoid plain full-bleed color bands and unpainted layout wrappers.
   return (framed(e)||s.boxShadow!=='none'||(fill&&(radius>=3||padding>=12)))&&!!text(e);
  };
  let cardCollections=0,cardShells=0;
  const cardSet=new Set(all.filter(cardLike));cardShells=cardSet.size;
  for(const p of [root,...all]){
   if(excluded(p))continue;
   const peers=[...p.children].filter(shown);
   const cards=peers.filter(e=>cardSet.has(e));
   if(cards.length<3||cards.length/peers.length<.6)continue;
   const media=cards.filter(e=>!!e.querySelector('img,picture,video,canvas,svg[role="img"]')).length;
   const interactive=cards.filter(e=>e.matches('a[href]')||!!e.querySelector('a[href],button,input,select,[role="button"]')).length;
   const short=cards.filter(e=>text(e).length<=100).length;
   cardCollections++;
   add('LOCAL_CARD_COLLECTION_REVIEW',[p,...cards],
    'Repeated painted shells: compare list/table/open flow or gallery/dashboard based on actual task. Independent objects can justify cards, but assess whether each visible frame is needed.',
    {cardCount:cards.length,visiblePeerCount:peers.length,mediaCount:media,interactiveCount:interactive,shortContentCount:short});
  }
  // Whole-scope surface coverage: independent of sibling count, class names or
  // transparent layout wrappers. Rectangular area is a triage signal, not pixels
  // painted or an aesthetic quota; media, panes and brand surfaces may be valid.
  const scopeRect=rect(root);
  const area=r=>Math.max(0,r.right-r.left)*Math.max(0,r.bottom-r.top);
  const clip=(a,b)=>({left:Math.max(a.left,b.left),right:Math.min(a.right,b.right),top:Math.max(a.top,b.top),bottom:Math.min(a.bottom,b.bottom)});
  const scopeBox={left:scopeRect.left,right:scopeRect.right,top:scopeRect.top,bottom:scopeRect.bottom};
  const viewportBox=clip(scopeBox,{left:0,top:0,right:innerWidth,bottom:innerHeight});
  const painted=e=>{
   if(excluded(e)||e.closest('nav,[role="navigation"],[role="tablist"],form,fieldset,dialog,[role="dialog"],button,[role="button"]')||!e.matches('div,section,article,aside,main,li,a,[role="region"],[role="listitem"]'))return false;
   const r=rect(e),s=style(e),p=e.parentElement;
   if(r.width<Math.max(100,scopeRect.width*.16)||r.height<72)return false;
   const radius=Math.max(...['TopLeft','TopRight','BottomLeft','BottomRight'].map(k=>px(s['border'+k+'Radius'])));
   const padding=px(s.paddingTop)+px(s.paddingBottom)+px(s.paddingLeft)+px(s.paddingRight);
   const fill=color(s.backgroundColor)&&p&&s.backgroundColor!==style(p).backgroundColor;
   const gradient=/gradient\(/i.test(s.backgroundImage);
   // Flat full-bleed landmark background is a base surface, not a card.
   const hard=framed(e)||s.boxShadow!=='none';
   if(e.matches('main,[role="main"]')&&!hard&&radius<3&&r.width>=scopeRect.width*.95)return false;
   return (hard||((fill||gradient)&&(radius>=3||padding>=12)))&&(!!text(e)||!!e.querySelector('img,picture,video,canvas,svg'));
  };
  const shells=all.filter(painted),shellSet=new Set(shells);
  const ancestorShell=e=>{for(let n=e.parentElement;n&&n!==root;n=n.parentElement)if(shellSet.has(n))return n;return null};
  const outerShells=shells.filter(e=>!ancestorShell(e));
  const depth=e=>{let d=1;for(let n=e.parentElement;n&&n!==root;n=n.parentElement)if(shellSet.has(n))d++;return d};
  // Union of axis-aligned rectangles avoids double-counting nested/overlapping shells.
  const union=boxes=>{
   const valid=boxes.filter(b=>area(b)>0),xs=[...new Set(valid.flatMap(b=>[b.left,b.right]))].sort((a,b)=>a-b);let sum=0;
   for(let i=1;i<xs.length;i++){
    const l=xs[i-1],r=xs[i];const spans=valid.filter(b=>b.left<r&&b.right>l).map(b=>[b.top,b.bottom]).sort((a,b)=>a[0]-b[0]);
    let total=0,start=null,end=null;
    for(const [a,b] of spans){if(start===null){start=a;end=b}else if(a>end){total+=end-start;start=a;end=b}else end=Math.max(end,b)}
    if(start!==null)total+=end-start;sum+=(r-l)*total;
   }return sum;
  };
  const ratio=(els,box)=>area(box)>0?Math.min(1,union(els.map(e=>clip(rect(e),box)))/area(box)):0;
  const rounded=n=>+n.toFixed(4);
  const scopeCoverage=ratio(outerShells,scopeBox),viewportCoverage=ratio(outerShells,viewportBox);
  const contentSurfaces={shellCount:shells.length,outerShellCount:outerShells.length,maxDepth:shells.reduce((m,e)=>Math.max(m,depth(e)),0),scopeCoverage:rounded(scopeCoverage),viewportCoverage:rounded(viewportCoverage),shells:outerShells.map(e=>({path:loc(e),scopeShare:rounded(ratio([e],scopeBox)),viewportShare:rounded(ratio([e],viewportBox)),nestedShells:shells.filter(n=>n!==e&&e.contains(n)).length}))};
  // Broad dominance triggers review even for two different-sized/dispersed panels.
  // The thresholds only select candidates; legitimate surfaces can be retained.
  const dominant=outerShells.length>=2&&Math.max(scopeCoverage,viewportCoverage)>=.35;
  for(const e of outerShells){
   const m=contentSurfaces.shells.find(x=>x.path===loc(e));
   const subjects=e.querySelectorAll('h1,h2,h3,h4,h5,h6,[role="heading"],section,article,[role="region"]').length;
   const large=Math.max(m.scopeShare,m.viewportShare)>=.55&&(subjects>=2||m.nestedShells>0);
   if((dominant&&Math.max(m.scopeShare,m.viewportShare)>=.06)||large)
    add('CONTENT_SURFACE_DOMINANCE_REVIEW',[e],'Major painted content surface: render a recomposed open/weak-shell alternative with the same data and controls. Retain only a task-justified surface; this is not a card ban.',{...m,scopeCoverage:contentSurfaces.scopeCoverage,viewportCoverage:contentSurfaces.viewportCoverage,outerShellCount:outerShells.length});
  }
  // Only compare genuinely nested, evenly inset circular corners; independent
  // controls, elliptical and asymmetrical corners are not forced into this geometry.
  const uniformRadius=e=>{
   const s=style(e),r=rect(e);
   const vals=['TopLeft','TopRight','BottomRight','BottomLeft'].map(k=>s['border'+k+'Radius']);
   if(vals.some(v=>!/^(\d+(?:\.\d+)?)px$/.test(v)))return null;
   const rs=vals.map(px);
   if(Math.max(...rs)-Math.min(...rs)>1)return null;
   return Math.min(rs[0],r.width/2,r.height/2);
  };
  for(const e of surfaces){
   const p=owner(e);if(p===e||!surfaces.includes(p)||!framed(e)||!framed(p))continue;
   const a=rect(p),b=rect(e),outer=uniformRadius(p),inner=uniformRadius(e);
   const inset=[b.left-a.left,a.right-b.right,b.top-a.top,a.bottom-b.bottom];
   if(outer===null||inner===null||outer<12||Math.min(...inset)<4||Math.max(...inset)-Math.min(...inset)>3)continue;
   const d=inset.reduce((x,y)=>x+y,0)/4,expected=Math.max(0,outer-d);
   if(Math.abs(inner-expected)>=6)add('LOCAL_INSET_SHAPE_REVIEW',[p,e],'Evenly inset painted frames have visibly different corner geometry. Check whether concentric treatment or removing the inner frame serves the actual design; independent shapes are valid.',{outerRadius:+outer.toFixed(1),innerRadius:+inner.toFixed(1),inset:+d.toFixed(1),concentricRadius:+expected.toFixed(1)});
  }
  // Inventory real painted auxiliary marks, without assuming that status labels
  // or brand/category illustrations are wrong. Only inspect explicit badge/chip hints.
  const badges=all.filter(e=>e.matches('[data-mf-badge],[class~="badge"],[class~="chip"],[class*="-badge"],[class*="-chip"]')&&!e.closest('button,input,select,[role="button"],[role="tab"],[role="option"]')&&!!text(e)&&text(e).length<=50&&(framed(e)||color(style(e).backgroundColor))&&rect(e).height<=40);
  const byRegion=new Map();
  for(const e of badges){const p=owner(e);if(!byRegion.has(p))byRegion.set(p,[]);byRegion.get(p).push(e);}
  for(const [p,items] of byRegion)if(items.length>=4)add('LOCAL_AUXILIARY_EMPHASIS_REVIEW',[p,...items],'Repeated painted badges/chips: inspect status, category, filter, count and plain metadata roles, and compare plain text. Legitimate taxonomy and state systems may retain them.',{paintedBadges:items.length});
  const material={gradientSurfaces:0,translucentSurfaces:0,backdropFilteredSurfaces:0};
  for(const e of all){
   const s=style(e),r=rect(e);
   if(r.width<24||r.height<16||e.closest('svg,canvas,pre'))continue;
   if(/(?:linear|radial|conic)-gradient\(/i.test(s.backgroundImage))material.gradientSurfaces++;
   const alpha=s.backgroundColor.match(/^rgba\([^,]+,[^,]+,[^,]+,\s*([0-9.]+)\)$/);
   if(alpha&&Number(alpha[1])>0&&Number(alpha[1])<1)material.translucentSurfaces++;
   const backdrop=s.backdropFilter||s.webkitBackdropFilter;
   if(backdrop&&backdrop!=='none')material.backdropFilteredSurfaces++;
  }
  // Material counts are informational only, never style penalties.
  const heading=e=>e.matches('h1,h2,h3,h4,h5,h6,[role="heading"]');
  const heads=all.filter(heading);
  for(const p of regions){
   const hs=heads.filter(h=>owner(h)===p||owner(owner(h))===p&&owner(h)!==root);
   const a=hs[0],b=hs[1];if(!a||!b||owner(a)!==p||owner(b)===p)continue;
   const ar=rect(a),br=rect(b);
   if(br.top>=ar.bottom&&br.top-ar.bottom<=Math.max(120,ar.height*4)&&px(style(a).fontSize)>px(style(b).fontSize)*1.15)
    add('LOCAL_SUBJECT_HIERARCHY_REVIEW',[a,b],'Outer region heading visually dominates nearby nested subject. Identify actual user-facing subject versus generic container label.');
  }
  // Same-parent, vertically stacked peers with equivalent tag/role and comparable footprint.
  // Compare actual gaps; do not compare unrelated title/body, intentional sections or responsive columns.
  for(const p of [root,...all]){
   if(excluded(p)||p.children.length<3||p.children.length>100)continue;
   const children=[...p.children].filter(e=>shown(e)&&!e.matches('hr,script,style,[role="separator"]')&&['static','relative','sticky'].includes(style(e).position));
   const key=e=>e.tagName+'|'+(e.getAttribute('role')||'')+'|'+(typeof e.className==='string'?e.className.trim().split(/\s+/).sort().join(' '):'');
   const pairs=[];
   for(let i=1;i<children.length;i++){
    const a=children[i-1],b=children[i],x=rect(a),y=rect(b);
    if(key(a)!==key(b)||x.height<12||y.height<12||Math.min(x.width,y.width)<60||Math.abs(x.width-y.width)>Math.min(x.width,y.width)*.15)continue;
    if(Math.min(x.right,y.right)-Math.max(x.left,y.left)<Math.min(x.width,y.width)*.8)continue;
    const gap=y.top-x.bottom;if(gap>=-1)pairs.push({a,b,gap:Math.max(0,gap),key:key(a)});
   }
   const groups=new Map();for(const q of pairs){if(!groups.has(q.key))groups.set(q.key,[]);groups.get(q.key).push(q)}
   for(const group of groups.values()){
    if(group.length<2)continue;const lo=Math.min(...group.map(q=>q.gap)),hi=Math.max(...group.map(q=>q.gap));
    if(hi-lo>=12&&hi>Math.max(1,lo)*2.5)add('LOCAL_PEER_RHYTHM_REVIEW',[p,...new Set(group.flatMap(q=>[q.a,q.b]))],'Comparable stacked peers have markedly different rendered gaps. Verify semantic grouping and intentional section breaks before normalizing.',{minGap:Math.round(lo),maxGap:Math.round(hi)});
   }
  }
  // Repeated short field fragments within peer rows, with differing remaining text.
  // Keep full labels/qualifiers/sources when rows need independent interpretation.
  for(const p of [root,...all]){
   if(excluded(p))continue;
   const rows=[...p.children].filter(e=>shown(e)&&e.matches('li,[role="listitem"],div,article,section')&&e.children.length>=2&&text(e).length<=500);
   if(rows.length<2||rows.length>100)continue;
   const buckets=new Map();
   for(const row of rows){
    const fragments=[...row.querySelectorAll('span,strong,b,small,label,dt')].filter(e=>shown(e)&&e.children.length===0).map(text).filter(t=>t.length>=2&&t.length<=80);
    for(const t of new Set(fragments)){if(!buckets.has(t))buckets.set(t,[]);buckets.get(t).push(row);}
   }
   const repeated=[...buckets.values()].filter(rs=>rs.length>=2&&new Set(rs.map(text)).size>=2);
   if(repeated.length)add('LOCAL_REPEATED_FIELD_REVIEW',[p,...new Set(repeated.flat())],'Peer records repeat short fields but contain different values. Consider shared context/grouping while preserving direction, qualifiers, per-record sources and accessible standalone meaning.',{repeatedFragments:repeated.length});
  }
  for(const e of all.filter(e=>e.matches('[class*="legend" i],[data-mf-legend]')&&!e.closest('fieldset')&&!e.parentElement?.matches('[class*="legend" i],[data-mf-legend]'))){
   const p=owner(e);if(p!==root)add('LOCAL_INFORMATION_OWNER_REVIEW',[p,e],'Check legend ownership: does it describe this local region or another visualization? Preserve proximity, responsive access and the complete meaning.');
  }
  for(const e of all.filter(e=>e.matches('summary,button[aria-expanded],[role="button"][aria-expanded]')&&!e.closest('nav,[role="navigation"],[role="tablist"],[role="listbox"],[role="menu"]'))){
   if(e.matches('summary')||e.getAttribute('aria-controls'))add('LOCAL_DISCLOSURE_REVIEW',[e],'Review disclosure marker/icon, open and closed states, focus, keyboard, content accessibility and shared component style. Semantic native details are valid.');
  }
  for(const e of all.filter(e=>e.matches('a[href]')&&!e.closest('nav,[role="navigation"],[role="tablist"]'))){
   const s=style(e),r=rect(e);
   if(framed(e)&&r.height>=32&&px(s.borderTopLeftRadius)>=r.height*.43)add('LOCAL_LINK_SHAPE_REVIEW',[e],'Navigation link rendered as a capsule action. Compare its actual priority, target size, shape language and a lighter alternative.');
  }
  // Composite editor candidates: a painted textarea inside a painted surface
  // with an independent action. Ordinary framed forms are not assumed wrong.
  const editors=all.filter(e=>e.matches('textarea,[contenteditable="true"][role="textbox"][aria-multiline="true"]'));
  for(const e of editors){
   const p=owner(e),s=style(e),a=rect(e),b=rect(p);
   if(!surfaces.includes(p)||p===e||!p.querySelector('button,[role="button"],input[type="submit"]')||a.width<b.width*.55)continue;
   const fill=color(s.backgroundColor)&&s.backgroundColor!==style(p).backgroundColor;
   if(framed(e)||fill||s.boxShadow!=='none')add('LOCAL_COMPOSITE_EDITOR_REVIEW',[p,e],'Painted multiline editor inside a painted action surface. Compare a unified composite with independently necessary field boundaries; preserve label, focus, validation, resize or controlled growth and submission.',{nativeResize:e.matches('textarea')&&s.resize!=='none'});
  }
  // Compare exact destinations or explicit controlled targets across local owners.
  // Same text alone cannot establish that two controls have the same behavior.
  const destinations=new Map();
  for(const e of all.filter(e=>e.matches('a[href],button[aria-controls],[role="button"][aria-controls]'))){
   const p=owner(e);
   let k='';
   if(e.matches('a[href]')){const href=e.getAttribute('href');if(href&&href!=='#'&&!/^(javascript:|mailto:|tel:)/i.test(href))k='href:'+e.href;}
   else{const ids=(e.getAttribute('aria-controls')||'').trim().split(/\s+/).filter(Boolean);if(ids.length&&ids.every(id=>document.getElementById(id)))k='controls:'+ids.sort().join(' ');}
   if(!k)continue;if(!destinations.has(k))destinations.set(k,[]);destinations.get(k).push({e,p});
  }
  for(const entries of destinations.values())if(new Set(entries.map(x=>x.p)).size>=2)
   add('CROSS_REGION_ACTION_TARGET_REVIEW',entries.map(x=>x.e),'Multiple regions expose the same explicit destination or controlled target. Verify actual action scope, current selection, discovery and return; intentional shortcuts may remain.');
  // Explicit notices only. Exact normalized text is a clue, not policy equivalence.
  const notices=all.filter(e=>e.matches('[role="alert"],[role="status"],[data-mf-required-notice]')&&text(e).length>=12&&text(e).length<=1000);
  const noticeGroups=new Map();
  for(const e of notices){const t=text(e);if(!noticeGroups.has(t))noticeGroups.set(t,[]);noticeGroups.get(t).push(e);}
  for(const items of noticeGroups.values()){
   const separate=items.filter(e=>!items.some(o=>o!==e&&o.contains(e)));
   if(new Set(separate.map(owner)).size>=2)add('CROSS_REGION_NOTICE_TIMING_REVIEW',separate,'Same explicit notice in separate regions. Review audience, trigger, severity and timing; preserve all safety, privacy, source and consent clauses and pre-action visibility. Repetition may be required.');
  }
  return {rootFound:true,candidates,coverage:{regions:regions.length,surfaces:surfaces.length,horizontalEdges:lines.length,headingCount:heads.length,cardCollections,cardShells,contentSurfaces,material,paintedBadges:badges.length,experience:{multilineEditors:editors.length,explicitActionTargets:destinations.size,explicitNotices:notices.length}},scope:'Local geometry/semantic candidates, not aesthetic verdicts. Inspect all meaningful regions, spacing, data, styles and states manually; no raw visible text exported.'};
 },selector);
}
