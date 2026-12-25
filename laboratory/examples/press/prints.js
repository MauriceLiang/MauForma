// Fictional editions. The three studies share facts and original plates, not layout.
const editions = [
  {id:'fold', name:'折光', en:'Refraction', year:2025, copies:80, size:[42,59.4],
   paper:'#fff0d6', inks:[['群青','#103799'],['朱红','#ff3514']],
   note:'透镜把落日切成两道弧。顺着朱红的倒影往下看，海平面在镜片边缘错开了一截。'},
  {id:'pool', name:'深潭', en:'Basin', year:2024, copies:120, size:[50,50],
   paper:'#f4afd2', inks:[['墨绿','#004d42'],['橙黄','#ff9000']],
   note:'一枚偏离中心的圆，牵动了整片水面。两组椭圆在右下角交叠，显出更深的墨色。'},
  {id:'bloom', name:'花期', en:'In bloom', year:2023, copies:60, size:[36,54],
   paper:'#f5f1df', inks:[['紫罗兰','#6225aa'],['玫红','#fa245f']],
   note:'花瓣由同一个椭圆旋转而来。每一层只移动几度，就能在花心织出细密的纹路。'}
];
let editionSequence=0;
function printSVG(art, plates=[true,true], offset=0) {
  const width=600, height=Math.round(width*art.size[1]/art.size[0]);
  const cx=width/2, cy=height/2;
  const repeat=(n,draw)=>Array.from({length:n},(_,i)=>draw(i)).join('');
  let layers,defs='';
  switch(art.id){
    case 'fold': {
      // In sRGB, low red marks the blue plate. Red minus green isolates
      // vermilion without re-inking the paper. Each instance owns its SVG IDs.
      const id='lens-'+(++editionSequence);
      defs=`<defs><image id="${id}" width="${width}" height="${height}" preserveAspectRatio="none" href="${refractionSource}"/>`;
      layers=art.inks.map(([,ink],k)=>{
        if(!plates[k])return '';
        const color=ink.slice(1).match(/../g).map(v=>'0 0 0 0 '+(parseInt(v,16)/255).toFixed(4));
        const alpha=k?'1.25 -1.25 0 0 -.08':'-1.17 0 0 0 1.17';
        defs+=`<filter id="${id}-ink${k}" color-interpolation-filters="sRGB"><feColorMatrix values="${color.join(' ')} ${alpha}"/></filter>`;
        return `<use href="#${id}" filter="url(#${id}-ink${k})"/>`;
      });
      defs+='</defs>';
      break;
    }
    case 'pool':
      layers=[0,1].map(k=>repeat(27,i=>`<ellipse cx="${cx+78*k}" cy="${cy+60*k}" rx="${282-i*10}" ry="${216-i*7}" transform="rotate(${i*3.3+k*46} ${cx+78*k} ${cy+60*k})" fill="none" stroke="${art.inks[k][1]}" stroke-width="${k?6:4}"/>`));
      break;
    case 'bloom':
      layers=[0,1].map(k=>repeat(42,i=>`<ellipse cx="300" cy="${cy-141}" rx="54" ry="197" transform="rotate(${(i*2+k)*360/84} 300 ${cy})" fill="none" stroke="${art.inks[k][1]}" stroke-width="3"/>`));
      break;
  }
  const ink=layers.map((paths,k)=>plates[k]?
    `<g style="mix-blend-mode:multiply" fill="${art.inks[k][1]}" transform="translate(${k*offset} 0)">${paths}</g>`:'').join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${art.name} · ${art.inks.filter((_,i)=>plates[i]).map(x=>x[0]).join('、')||'纸张'}" style="isolation:isolate">${defs}<rect width="100%" height="100%" fill="${art.paper}"/>${ink}</svg>`;
}
