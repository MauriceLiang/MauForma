// Original local route study with an analytic shared-subject spring.
import { createRectTransition } from "../../../../resources/implementations/motion/rect-transition.mjs";
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const shell=$('#shell'),nav=$('#nav'),indicator=$('#indicator'),work=$('#work'),subject=$('#subject'),title=$('#subject-title'),context=$('#context'),settings=$('#settings-panel'),status=$('#status');
const reduced=matchMedia('(prefers-reduced-motion: reduce)'),system=matchMedia('(prefers-color-scheme: dark)');
const subjectMotion=createRectTransition(subject,{
 onRetarget:detail=>subject.dispatchEvent(new CustomEvent('mf-subject-retarget',{detail})),
});
const routes=['overview','detail','settings'],animations=new Map();let current=null,epoch=0,returnScroll=0,returnFocus=null,themeChoice=null;
try{themeChoice=localStorage.getItem('mf-continuity-theme');$('#disable-motion').checked=localStorage.getItem('mf-continuity-motion')==='off'}catch{}
const motionAllowed=()=>!reduced.matches&&!$('#disable-motion').checked&&typeof subject.animate==='function';
const applyMotionPolicy=()=>{document.documentElement.dataset.motion=motionAllowed()?'on':'off';if(!motionAllowed())settle()};
function applyTheme(){
 const value=themeChoice==='dark'||themeChoice==='light'?themeChoice:system.matches?'dark':'light';
 const button=$('#theme');
 document.documentElement.dataset.theme=value;
 button.textContent=value==='dark'?'Light mode':'Dark mode';
 button.setAttribute('aria-label',`Switch to ${button.textContent.toLowerCase()}`);
}
function save(k,v){try{v===null?localStorage.removeItem(k):localStorage.setItem(k,v)}catch{}}
function setTheme(v){themeChoice=v;save('mf-continuity-theme',v);applyTheme()}
$('#theme').addEventListener('click',()=>setTheme(document.documentElement.dataset.theme==='dark'?'light':'dark'));
$('#system-theme').addEventListener('click',()=>setTheme(null));
system.addEventListener('change',applyTheme);
$('#disable-motion').addEventListener('change',()=>{save('mf-continuity-motion',$('#disable-motion').checked?'off':null);applyMotionPolicy()});
function rect(el){if(el.hidden||!el.getClientRects().length)return null;const {x,y,width,height}=el.getBoundingClientRect();return width>0&&height>0?{x,y,width,height}:null}
function cancelAll(){subjectMotion.clear();for(const a of animations.values())a.cancel();animations.clear();nav.classList.remove('is-moving')}
function setIndicator(route){const a=$('[data-route="'+route+'"]');if(!a)return;indicator.style.width=a.offsetWidth+'px';indicator.style.height=a.offsetHeight+'px';indicator.style.left=a.offsetLeft+'px';indicator.style.top=a.offsetTop+'px'}
function settle(){++epoch;cancelAll();if(current)setIndicator(current)}
function flip(el,before,after,kind,ms,owner){
 if(!before||!after||!motionAllowed())return;
 const dx=before.x-after.x,dy=before.y-after.y,sx=kind==='scale'?before.width/after.width:1,sy=kind==='scale'?before.height/after.height:1;
 if(Math.abs(dx)+Math.abs(dy)+Math.abs(sx-1)+Math.abs(sy-1)<.05)return;
 const from='translate('+dx+'px,'+dy+'px) scale('+sx+','+sy+')';
 const a=el.animate([{transform:from},{transform:'none'}],{duration:ms,easing:'cubic-bezier(.22,.74,.22,1)',fill:'none'});
 animations.set(el,a);
 a.finished.then(()=>{if(epoch===owner&&animations.get(el)===a){animations.delete(el);if(el===indicator)nav.classList.remove('is-moving')}},()=>{});
 return a;
}
function contextFor(route){
 if(route==='overview')return '<div class="collection"><div><h2>Collection note</h2><p class="lede">The subject can be opened for additional illustrative specifications. Its image and title carry through to the next view.</p><a class="linkbutton" id="open-detail" href="#detail">Inspect instrument →</a></div><div><h2>Sample overview</h2><div class="specs"><div><span>Object ID</span><strong>07</strong></div><div><span>Aperture</span><strong>32 mm</strong></div><div><span>Category</span><strong>Field</strong></div></div></div></div>';
 return '<h2>Illustrative specifications</h2><div class="specs"><div><span>Object ID</span><strong>07</strong></div><div><span>Optical aperture</span><strong>32 mm</strong></div><div><span>Housing</span><strong>Alloy</strong></div></div><p class="detail-note"><strong>Sample record.</strong> The dimensions and illustration are fictional; no measurement is inferred from the artwork.</p><a class="linkbutton" id="return-overview" href="#overview">← Return to collection</a>';
}
function routeFromHash(){const r=location.hash.slice(1);return routes.includes(r)?r:'overview'}
function go(route,{historyMode='push',focus=false,origin=null}={}){
 if(!routes.includes(route))route='overview';
 if(current===route){if(historyMode==='push'&&location.hash!=='#'+route)history.pushState(null,'','#'+route);return}
 const old=current,shared=old&&old!=='settings'&&route!=='settings',prevIndicator=rect(indicator),prevSubject=shared?rect(subject):null,prevTitle=shared?rect(title):null;
 const inherited=shared?subjectMotion.velocity():{};
 const owner=++epoch;cancelAll(); // sample visible geometry and velocity before cancellation
 if(old==='overview'&&route==='detail'){returnScroll=scrollY;returnFocus=origin?.id==='open-detail'?'#open-detail':null}
 if(historyMode==='push')history.pushState(null,'','#'+route);
 if(historyMode==='replace')history.replaceState(null,'','#'+route);
 current=route;
 for(const a of $$('nav a')){if(a.dataset.route===route)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')}
 settings.hidden=route!=='settings';work.hidden=route==='settings';
 if(route!=='settings'){work.dataset.route=route;context.innerHTML=contextFor(route)}
 $('#breadcrumb').textContent=route==='settings'?'Workspace / Preferences':route==='detail'?'Collection / 07 / Details':'Collection / 07';
 status.textContent=route==='settings'?'Preferences':route==='detail'?'Instrument details':'Collection';
 if(route==='overview'&&old==='detail')scrollTo({top:returnScroll,behavior:'instant'});else if(old)scrollTo({top:0,behavior:'instant'});
 if(focus){if(route==='settings')$('#settings-title').focus({preventScroll:true});else if(route==='overview'&&old==='detail'&&returnFocus)$(returnFocus)?.focus({preventScroll:true});else{title.tabIndex=-1;title.focus({preventScroll:true})}}
 setIndicator(route);
 // The title changes font size at the commit boundary; only its position moves.
 if(shared&&motionAllowed()){subjectMotion.start(prevSubject,rect(subject),inherited);flip(title,prevTitle,rect(title),'position',330,owner)}
 const indicatorAnimation=flip(indicator,prevIndicator,rect(indicator),'scale',240,owner);
 if(indicatorAnimation)nav.classList.add('is-moving');
 if(old&&route!=='settings'&&motionAllowed()){
   const a=context.animate([{opacity:.65,transform:'translateY(5px)'},{opacity:1,transform:'none'}],{duration:200,easing:'ease-out'});animations.set(context,a);a.finished.then(()=>{if(epoch===owner&&animations.get(context)===a)animations.delete(context)},()=>{});
 }
}
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||e.button!==0)return;const r=a.hash.slice(1);if(!routes.includes(r))return;e.preventDefault();go(r,{focus:!a.closest('nav'),origin:a})});
addEventListener('popstate',()=>go(routeFromHash(),{historyMode:'none',focus:true}));
addEventListener('hashchange',()=>go(routeFromHash(),{historyMode:'none',focus:true}));
addEventListener('resize',settle);addEventListener('pagehide',settle);
document.addEventListener('visibilitychange',()=>{if(document.hidden)settle()});
reduced.addEventListener('change',applyMotionPolicy);
applyTheme();applyMotionPolicy();go(routeFromHash(),{historyMode:'replace'});
if(document.fonts?.ready)document.fonts.ready.then(()=>{if(animations.size===0)setIndicator(current)});
