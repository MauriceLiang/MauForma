const container=document.querySelector('#items'),count=document.querySelector('#count'),query=document.querySelector('#query'),kind=document.querySelector('#kind');
const labels={'design-study':'产品研究 · 待视觉评审','technique-study':'技术研究 · 非生产模板','diagnostic':'机制诊断 · 不作为精品参考'};
try{
 const response=await fetch('./catalog.json');if(!response.ok)throw Error('Cannot load catalog');
 const db=await response.json();
 function render(){const term=query.value.trim().toLowerCase();const matches=db.entries.filter(e=>e.launch==='static'&&(!kind.value||e.kind===kind.value)&&(!term||(e.title+' '+e.path+' '+e.category).toLowerCase().includes(term)));container.replaceChildren();count.textContent=matches.length+' 个实验';
 for(const e of matches){const row=document.createElement('article');row.className='entry';const meta=document.createElement('div'),h=document.createElement('h3'),p=document.createElement('p'),s=document.createElement('small'),a=document.createElement('a');h.textContent=e.title;p.textContent=e.path;s.textContent=labels[e.kind];meta.append(h,p,s);a.href='../'+e.path;a.textContent='打开';a.target='_blank';a.rel='noopener';a.setAttribute('aria-label','打开 '+e.title);row.append(meta,a);container.append(row)}}
 query.addEventListener('input',render);kind.addEventListener('change',render);render();
}catch(error){count.textContent='无法加载实验目录。请从仓库根目录通过 HTTP 服务打开本页。'}
