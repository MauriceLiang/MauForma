// Read interrupted positions before the update. All data and focus changes
// happen synchronously, regardless of animation or reduced motion settings.
const reducedMotion=matchMedia('(prefers-reduced-motion: reduce)');
const moving=new Set();
function travel(node,frames,ms){
  if(reducedMotion.matches||!node.animate)return;
  const animation=node.animate(frames,{duration:ms,easing:'cubic-bezier(.2,.78,.22,1)'});
  moving.add(animation);
  const release=()=>moving.delete(animation);
  animation.onfinish=release;
  animation.oncancel=release;
}
reducedMotion.addEventListener('change',()=>{
  if(reducedMotion.matches)for(const animation of moving)animation.cancel();
});

function rearrange(parent,next){
  const previous=new Map([...parent.children].map(el=>[el.dataset.key,el.getBoundingClientRect()]));
  parent.replaceChildren(...next);
  if(reducedMotion.matches||!previous.size)return;
  const moves=next.map(node=>{
    const from=previous.get(node.dataset.key),to=node.getBoundingClientRect();
    return from&&[node,from.x-to.x,from.y-to.y];
  });
  for(const move of moves){
    if(!move)continue;
    const [node,x,y]=move;
    if(Math.hypot(x,y)<1)continue;
    travel(node,[{transform:`translate(${x}px,${y}px)`},{transform:'none'}],300);
  }
}
