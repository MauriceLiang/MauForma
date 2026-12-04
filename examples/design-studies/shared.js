// Independently authored helpers. No remote assets or runtime dependencies.
export const $=(s,root=document)=>root.querySelector(s);
export const $$=(s,root=document)=>Array.from(root.querySelectorAll(s));
export function theme(){
 const control=$('#theme');if(!control)return;
 let saved;try{saved=localStorage.getItem('mf-study-theme')}catch{}
 const apply=t=>{document.documentElement.dataset.theme=t;control.textContent=t==='dark'?'Light appearance':'Dark appearance';control.setAttribute('aria-pressed',String(t==='dark'))};
 apply(saved==='dark'||saved==='light'?saved:matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
 control.addEventListener('click',()=>{const t=document.documentElement.dataset.theme==='dark'?'light':'dark';apply(t);try{localStorage.setItem('mf-study-theme',t)}catch{}});
}
export function pressed(group,active){$$(group).forEach(b=>b.setAttribute('aria-pressed',String(b===active)))}
export function downloadCsv(name,rows){
 const quote=v=>'"'+String(v).replaceAll('"','""')+'"';
 const blob=new Blob([rows.map(r=>r.map(quote).join(',')).join('\n')],{type:'text/csv;charset=utf-8'});
 const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
export function trend(svg,values){
 const max=Math.max(1,...values)*1.1;const pts=values.map((v,i)=>[34+i*310/Math.max(1,values.length-1),132-v/max*112]);
 svg.setAttribute('viewBox','0 0 360 156');
 svg.innerHTML=[0,1,2].map(i=>'<path d="M34 '+(20+i*56)+' H344" stroke="var(--line)" stroke-dasharray="3 4"/>').join('')+
 '<path d="M'+pts.map(p=>p.join(' ')).join(' L')+' L344 132 H34 Z" fill="var(--soft)"/><polyline points="'+pts.map(p=>p.join(',')).join(' ')+'" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>'+
 '<text x="6" y="24">'+Math.round(max)+'</text><text x="6" y="136">0</text><text x="34" y="151">Start</text><text x="344" y="151" text-anchor="end">End</text>';
 svg.setAttribute('aria-label','Trend values: '+values.join(', '));
}
