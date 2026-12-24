const container=document.querySelector('#items'),count=document.querySelector('#count'),query=document.querySelector('#query'),kind=document.querySelector('#kind');
const labels={'design-study':'产品研究 · 待视觉评审','technique-study':'技术研究 · 非生产模板','diagnostic':'机制诊断 · 不作为精品参考'};
// Use the actual artwork. White areas of each plate transmit the paper color.
const art={...editions[0],paper:'#ffffff'};
document.querySelector('#red').innerHTML=printSVG(art,[false,true]);
document.querySelector('#blue').innerHTML=printSVG(art,[true,false]);
const split=document.querySelector('#split'), stage=document.querySelector('.stage');
function separate(){
 stage.classList.toggle('split',split.checked);
 stage.setAttribute('aria-label',split.checked?'折光，分离的朱红与群青印版':'折光，群青波纹与朱红圆形叠印');
}
split.addEventListener('change',separate);
separate();
const clear=document.querySelector('#clear');
async function loadCatalog(){
try{
 const response=await fetch('./catalog.json');if(!response.ok)throw Error('Cannot load catalog');
 const db=await response.json();
 function render(){const category=kind.querySelector(':checked').value;const term=query.value.trim().toLowerCase();const matches=db.entries.filter(e=>e.launch==='static'&&(!category||e.kind===category)&&(!term||(e.title+' '+e.path+' '+e.category).toLowerCase().includes(term)));container.replaceChildren();count.textContent=matches.length?matches.length+' 个实验':'没有匹配的实验';clear.hidden=matches.length>0;
 for(const e of matches){const row=document.createElement('article');row.className='entry';const meta=document.createElement('div'),h=document.createElement('h3'),p=document.createElement('p'),s=document.createElement('small'),a=document.createElement('a');h.textContent=e.title;p.textContent=e.path;s.textContent=labels[e.kind];meta.append(h,p,s);a.href='../'+e.path;a.textContent='打开 ↗';a.target='_blank';a.rel='noopener';a.setAttribute('aria-label','打开 '+e.title);row.append(meta,a);container.append(row)}}
 clear.onclick=()=>{kind.querySelector('input').checked=true;query.value='';render();query.focus()};
 query.addEventListener('input',render);kind.addEventListener('change',render);render();
}catch(error){count.textContent='无法加载实验目录。请从仓库根目录通过 HTTP 服务打开本页。'}
}
loadCatalog();
