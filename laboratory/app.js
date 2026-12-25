const container=document.querySelector('#items'),count=document.querySelector('#count'),query=document.querySelector('#query'),kind=document.querySelector('#kind');
const groups={
 'design-study':['产品研究','待视觉评审'],
 'technique-study':['创意技术','仅供技术研究'],
 'diagnostic':['机制诊断','用于排查问题']
};
// Use the actual artwork. White areas of each plate transmit the paper color.
const art={...editions[0],paper:'#ffffff'};
document.querySelector('#red').innerHTML=printSVG(art,[false,true]);
document.querySelector('#blue').innerHTML=printSVG(art,[true,false]);
const split=document.querySelector('#split'), stage=document.querySelector('.stage');
function separate(){
 stage.classList.toggle('split',split.checked);
 stage.setAttribute('aria-label',split.checked?'折光，分离的朱红与群青印版':'折光，群青海浪与朱红落日透过海面上的透镜折射');
}
split.addEventListener('change',separate);
separate();
const clear=document.querySelector('#clear');
async function loadCatalog(){
try{
 const response=await fetch('./catalog.json');if(!response.ok)throw Error('Cannot load catalog');
 const db=await response.json();
 const entries=db.entries.filter(e=>e.launch==='static');
 function render(){
   const category=kind.querySelector(':checked').value;
   const term=query.value.trim().toLowerCase();
   const matches=entries.filter(e=>(!category||e.kind===category)&&
     [e.title,e.keywords,e.path,e.category].join(' ').toLowerCase().includes(term));
   container.replaceChildren();
   count.textContent=matches.length?matches.length+' 个实验':'没有匹配的实验';
   clear.hidden=matches.length>0;
   for(const [key,[title,hint]] of Object.entries(groups)){
     const items=matches.filter(e=>e.kind===key);
     if(!items.length)continue;
     const group=document.createElement('section');
     const heading=document.createElement('div'), h=document.createElement('h3');
     const note=document.createElement('small'), list=document.createElement('ul');
     h.textContent=title;
     note.textContent=hint;
     heading.append(h,note);
     for(const e of items){
       const row=document.createElement('li'), a=document.createElement('a');
       row.className='entry';
       a.href='../'+e.path;
       a.textContent=e.title;
       a.target='_blank';
       a.rel='noopener';
       a.setAttribute('aria-label',e.title+'（在新标签页打开）');
       row.append(a);
       list.append(row);
     }
     group.append(heading,list);
     container.append(group);
   }
 }
 clear.onclick=()=>{kind.querySelector('input').checked=true;query.value='';render();query.focus()};
 query.addEventListener('input',render);kind.addEventListener('change',render);render();
}catch(error){count.textContent='无法加载实验目录。请从仓库根目录通过 HTTP 服务打开本页。'}
}
loadCatalog();
