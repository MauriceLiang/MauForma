/** Page identity and copy inventory: candidates, never an automatic deletion engine. */
export async function auditInformationNecessity(page,{selector='body'}={}){
 return page.evaluate(selector=>{
  const root=document.querySelector(selector),main=root?.matches('main,[role="main"]')?root:root?.querySelector('main,[role="main"]')||root;
  if(!root)return {rootFound:false,candidates:[],coverage:{headings:0,introductions:0,notices:0}};
  const loc=e=>{if(e.id&&document.querySelectorAll('#'+CSS.escape(e.id)).length===1)return '#'+CSS.escape(e.id);
   const a=[];for(let n=e;n&&n!==document.body&&n.parentElement;n=n.parentElement)a.unshift(n.localName+':nth-child('+([...n.parentElement.children].indexOf(n)+1)+')');return 'body'+(a.length?' > '+a.join(' > '):'')};
  const shown=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);
   return r.width>2&&r.height>2&&!e.closest('[hidden],[inert],[aria-hidden="true"]')&&s.visibility==='visible'&&s.display!=='none'&&Number(s.opacity)>0&&e.checkVisibility?.({checkOpacity:true,checkVisibilityCSS:true})!==false};
  const label=e=>(e.innerText||e.textContent||'').trim();
  const norm=t=>t.normalize('NFKC').toLowerCase().replace(/[\p{P}\p{Z}\s]/gu,'');
  const related=(a,b)=>{
   a=norm(a);b=norm(b);if(a.length<3||b.length<3||a.length>100||b.length>100)return false;
   const [short,long]=a.length<=b.length?[a,b]:[b,a];
   if(long.includes(short))return short.length/long.length>=.45;
   // Character pairs also work in languages without whitespace. Lexical resemblance is not semantic equivalence.
   const pairs=s=>new Set(Array.from(s).slice(0,-1).map((c,i)=>c+Array.from(s)[i+1]));
   const x=pairs(short),y=pairs(long);
   return [...x].filter(p=>y.has(p)).length/Math.max(1,x.size)>=.66;
  };
  const all=(scope,q)=>[...scope.querySelectorAll(q)].filter(shown);
  const candidates=[];
  const add=(code,els,detail)=>{const paths=[...new Set(els.map(loc))].sort();if(!candidates.some(c=>c.code===code&&JSON.stringify(c.paths)===JSON.stringify(paths)))candidates.push({code,paths,detail,metrics:{}})};
  const nav=all(document.body,'nav a[aria-current]:not([aria-current="false"]),[role="navigation"] [aria-current]:not([aria-current="false"]),[role="tab"][aria-selected="true"],nav [aria-selected="true"]');
  const headings=all(main,'h1,h2,h3,h4,h5,h6,[role="heading"]');
  const introNodes=new Set(),noticeNodes=new Set();
  const isPageHeading=e=>e.matches('h1,[role="heading"][aria-level="1"]')||!!e.closest('[data-mf-page-header],.page-header,.page-heading,.page-intro,.workspace-header');
  const adjacentCopy=e=>{
   const out=[];
   for(let n=e,i=0;n&&n!==main&&i<3;n=n.parentElement,i++){
    if(i>0&&n.querySelectorAll('h1,h2,h3,h4,h5,h6,[role="heading"]').length!==1)break;
    let sib=n.nextElementSibling;
    for(let j=0;sib&&j<3;j++,sib=sib.nextElementSibling){
     if(!shown(sib))continue;
     if(sib.matches('p,[data-mf-page-description],.page-description,.page-lead,.subtitle,.description')&&label(sib))out.push(sib);
     else break;
    }
   }
   return out;
  };
  for(const h of headings){
   if(h.closest('nav,[role="navigation"],[role="tablist"],dialog,[role="dialog"]'))continue;
   const matches=nav.filter(n=>related(label(n),label(h)));
   const pageLike=isPageHeading(h)||matches.length>0;
   if(pageLike)add('PAGE_IDENTITY_NECESSITY_REVIEW',[h], 'Review visible page/section title independently of navigation: what task information would be lost without its visual header? Check semantic heading and route orientation.');
   for(const n of matches)add('NAV_HEADING_SEMANTIC_REVIEW',[n,h],'Active navigation and heading share wording; compare their actual information roles, including paraphrases, not just literal duplicates.');
   // All adjacent copy under page-like titles is reviewed even when text is completely different.
   if(pageLike)for(const p of adjacentCopy(h)){
    if(introNodes.has(p))continue;introNodes.add(p);
    add('PAGE_INTRO_NECESSITY_REVIEW',[p],'Review each clause of introductory copy against the task, navigation and controls; preserve unique constraints, sources, guidance and warnings.');
   }
  }
  // Standalone intro components (including those without a semantic heading).
  for(const p of all(main,'[data-mf-page-description],.page-description,.page-lead,.page-intro > p,.page-header > p,.page-heading > p')){
   if(!label(p)||introNodes.has(p))continue;introNodes.add(p);
   add('PAGE_INTRO_NECESSITY_REVIEW',[p],'Standalone introduction requires clause-level added-value and placement review.');
  }
  // Explicit notice roles are inventory hints; non-marked safety/permission/data notes still require manual review.
  for(const e of all(main,'[role="alert"],[role="status"],[data-mf-required-notice]')){
   if(!label(e)||noticeNodes.has(e))continue;noticeNodes.add(e);
   add('NOTICE_PRESERVATION_REVIEW',[e],'Review actual safety, state or constraint information; do not discard necessary meaning or hide time-critical guidance.');
  }
  const navLinks=all(document.body,'nav a[href],[role="navigation"] a[href]');
  const href=e=>{try{const u=new URL(e.getAttribute('href'),document.baseURI);return u.origin===location.origin?u.pathname+u.search+u.hash:null}catch{return null}};
  // Same wording can be appropriate within a collection. Surface only
  // ambiguous repetitions with distinct destinations, never URLs or copy.
  const generic=new Set(['learnmore','readmore','viewmore','explore','getstarted','了解更多','查看详情','查看更多','立即体验','立即开始']);
  const repeated=new Map();
  for(const a of all(main,'a[href]')){
   if(a.closest('nav,[role="navigation"]'))continue;
   const text=norm(label(a)).replace(/[→↗›»]/gu,'');
   if(!generic.has(text))continue;
   let url;try{url=new URL(a.href,document.baseURI)}catch{continue}
   if(!['https:','http:','file:','about:'].includes(url.protocol))continue;
   if(!repeated.has(text))repeated.set(text,new Map());
   const destinations=repeated.get(text);
   if(!destinations.has(url.href))destinations.set(url.href,a);
  }
  for(const destinations of repeated.values()){
   if(destinations.size>1)add('AMBIGUOUS_LINK_LABEL_REVIEW',[...destinations.values()],
    'Repeated action leads to different destinations. Check visible context and accessible names. Keep a consistent action when its object is clear.');
  }
  for(const a of all(main,'a[href]')){
   if(a.closest('nav,[role="navigation"],article,[role="listitem"]'))continue;
   const dest=href(a);if(!dest)continue;
   const n=navLinks.find(n=>n!==a&&href(n)===dest);
   if(n)add('DUPLICATE_NAV_ENTRY_REVIEW',[a,n],'Same internal destination exists in navigation and content; verify contextual shortcut value before retaining or removing it.');
  }
  return {rootFound:true,candidates,coverage:{headings:headings.length,activeNavigation:nav.length,introductions:introNodes.size,notices:noticeNodes.size,documentTitlePresent:!!document.title.trim()},scope:'Rendered heuristic inventory; inspect actual semantics, nonstandard heading wrappers, paraphrases and notices manually. No visible text exported.'};
 },selector);
}
