/* A rendered camera move, scrubbed by scroll. ncFilm({dir,frames,wide,tall}) returns a player.
   Frames: <dir>/d/000.webp… (16:9) and <dir>/p/000.webp… (9:16). They load coarse to fine, so a rough version of the whole
   move is ready early, and only the frames near the current one stay decoded. */
(function(){
"use strict";
window.ncFilm=function(o){
  const N=o.frames,DIR=o.dir,KEEP=7,wide=o.wide||[1920,1080],tall=o.tall||[900,1600];
  let set="",step=1,blob=[],bmp=new Map(),busy=new Set(),run=0,cb=()=>{};
  const name=(s,i)=>`${DIR}/${s}/${String(i).padStart(3,"0")}.webp`,pick=()=>innerWidth/innerHeight<.8?"p":"d";
  function load(coarse,onframe){
    cb=onframe||cb;const s=pick(),st=coarse?4:1;if(s===set&&st>=step&&blob.length)return;
    if(s!==set)drop();
    set=s;step=st;const id=++run,todo=[];
    for(let g=16;g>=st;g/=2)for(let i=0;i<N;i+=g)if(!blob[i]&&!todo.includes(i))todo.push(i);
    const next=()=>{if(id!==run||!todo.length)return;const i=todo.shift();
      fetch(name(s,i)).then(r=>r.ok?r.blob():null).then(b=>{if(id===run&&b){blob[i]=b;cb()}}).catch(()=>{}).then(next)};
    for(let k=0;k<6;k++)next();
  }
  function drop(){run++;for(const b of bmp.values())b.close();bmp.clear();busy.clear();blob=[];set=""}
  function want(i){
    if(!blob[i]||bmp.has(i)||busy.has(i)||busy.size>3)return;busy.add(i);const b=blob[i];
    createImageBitmap(b).then(x=>{busy.delete(i);if(blob[i]!==b){x.close();return}bmp.set(i,x);cb()}).catch(()=>{busy.delete(i);if(blob[i]===b)blob[i]=null});
  }
  /* draws the film at 0..1, covering W x H; returns false while nothing is ready.
     mix is the share of the way between two frames that is spent fading: 1 fades all the way, less keeps each frame sharp for longer */
  function draw(g,W,H,at,zoom,ox,mix){
    const x=Math.max(0,Math.min(1,at))*(N-1);let a=-1,b=-1;
    for(let i=Math.floor(x);i>=0;i--)if(blob[i]){want(i);break}
    for(let i=Math.ceil(x);i<N;i++)if(blob[i]){want(i);break}
    for(let d=1;d<5;d++){want(Math.round(x)+d);want(Math.round(x)-d)}
    for(const i of bmp.keys()){if(i<=x&&(a<0||i>a))a=i;if(i>=x&&(b<0||i<b))b=i}
    for(const[i,m]of bmp)if(i!==a&&i!==b&&Math.abs(i-x)>KEEP){m.close();bmp.delete(i)}
    if(a<0&&b<0)return false;if(a<0)a=b;if(b<0)b=a;
    const put=(i,al)=>{const m=bmp.get(i),s=Math.max(W/m.width,H/m.height)*(zoom||1),w=m.width*s,h=m.height*s;g.globalAlpha=al;g.drawImage(m,(W-w)/2+(ox||0)*(w-W)/2,(H-h)/2,w,h);g.globalAlpha=1};
    let t=b>a?(x-a)/(b-a):0;if(mix)t=Math.max(0,Math.min(1,(t-.5)/mix+.5));
    if(o.blend!==false&&b-a<=(o.blendMax||1)){if(t>.99)put(b,1);else{put(a,1);if(t>.01)put(b,t)}}else put(t<.5?a:b,1); // frames far apart would ghost, so only neighbours are mixed
    return true;
  }
  return{load,drop,draw,frames:N,still:i=>name(pick(),i),get size(){return pick()==="p"?tall:wide}};
};
})();
