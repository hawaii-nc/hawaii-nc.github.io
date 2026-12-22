/* Convergence film: a rendered camera move over New York, scrubbed by scroll.
   Frames live in assets/img/converge/film/d (16:9) and /p (9:16), made in Blender from the city's own 3D building model.
   They load coarse to fine, so a rough version of the whole move is ready early. Only the frames near the current one are kept decoded. */
(function(){
"use strict";
const N=81,DIR="assets/img/converge/film/",KEEP=7;
let set="",step=1,blob=[],bmp=new Map(),busy=new Set(),run=0,cb=()=>{};
const name=(s,i)=>DIR+s+"/"+String(i).padStart(3,"0")+".webp";
const pick=()=>innerWidth/innerHeight<.8?"p":"d";
function load(coarse,onframe){
  cb=onframe||cb;const s=pick(),st=coarse?4:1;if(s===set&&st>=step&&blob.length)return;
  if(s!==set){for(const b of bmp.values())b.close();bmp.clear();busy.clear();blob=[]}
  set=s;step=st;const id=++run,todo=[];
  for(let g=16;g>=st;g/=2)for(let i=0;i<N;i+=g)if(!blob[i]&&!todo.includes(i))todo.push(i);
  const next=()=>{if(id!==run||!todo.length)return;const i=todo.shift();
    fetch(name(s,i)).then(r=>r.ok?r.blob():null).then(b=>{if(id===run&&b){blob[i]=b;cb()}}).catch(()=>{}).then(next)};
  for(let k=0;k<6;k++)next();
}
function want(i){
  if(!blob[i]||bmp.has(i)||busy.has(i)||busy.size>3)return;busy.add(i);const id=run,b=blob[i];
  createImageBitmap(b).then(x=>{busy.delete(i);if(blob[i]!==b){x.close();return}bmp.set(i,x);cb()}).catch(()=>{busy.delete(i);if(blob[i]===b)blob[i]=null});
}
/* draws the film at position 0..1; returns false while nothing is ready */
function draw(g,W,H,at,zoom,ox){
  const x=Math.max(0,Math.min(1,at))*(N-1);let a=-1,b=-1;
  for(let i=Math.floor(x);i>=0;i--)if(blob[i]){want(i);break}
  for(let i=Math.ceil(x);i<N;i++)if(blob[i]){want(i);break}
  for(let d=1;d<5;d++){want(Math.round(x)+d);want(Math.round(x)-d)}
  for(const i of bmp.keys()){if(i<=x&&(a<0||i>a))a=i;if(i>=x&&(b<0||i<b))b=i}
  for(const[i,m]of bmp)if(i!==a&&i!==b&&Math.abs(i-x)>KEEP){m.close();bmp.delete(i)}
  if(a<0&&b<0)return false;if(a<0)a=b;if(b<0)b=a;
  const put=(i,o)=>{const m=bmp.get(i),s=Math.max(W/m.width,H/m.height)*zoom,w=m.width*s,h=m.height*s;g.globalAlpha=o;g.drawImage(m,(W-w)/2+ox*(w-W)/2,(H-h)/2,w,h);g.globalAlpha=1};
  const t=b>a?(x-a)/(b-a):0;
  if(b-a<=2){put(a,1);if(t>.01)put(b,t)}else put(t<.5?a:b,1);  // far-apart frames would ghost, so only neighbours are blended
  return true;
}
window.cvFilm={load,draw,still:i=>name(pick(),i),get size(){return set==="p"?[900,1600]:[1920,1080]}};
})();
