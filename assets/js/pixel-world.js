/* Pixel worlds: every section after the hero ends in a living pixel-art strip of the current universe,
   and a few pixel critters perch on the section titles. Spider-Verse gets comic New York (rooftops, the
   bridge, a subway cross-section, night rooftops); Night City gets megablocks, the badlands highway, the
   undercity and a rainy rooftop. Art is drawn at 1/3 resolution and scaled up with crisp pixels.
   Only strips on screen animate; lite mode and reduced motion get one still frame. */
(function(){
"use strict";
const root=document.documentElement;
const skin=()=>root.dataset.skin||"spider";
const REDUCE=matchMedia("(prefers-reduced-motion: reduce)").matches;
const still=()=>REDUCE||(window.ncLite&&window.ncLite());
const PX=3,PERCH_PX=4; // css px per art pixel (strips / perched critters)

/* ---------- helpers ---------- */
const rng=s=>()=>((s=(s*16807)%2147483647)/2147483647);
const make=(w,h)=>{const c=document.createElement("canvas");c.width=w;c.height=h;const g=c.getContext("2d");g.imageSmoothingEnabled=false;return{c,g}};
const box=(g,x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h))};
function line(g,x0,y0,x1,y1,c){ // 1px pixel line
  x0=Math.round(x0);y0=Math.round(y0);x1=Math.round(x1);y1=Math.round(y1);g.fillStyle=c;
  const dx=Math.abs(x1-x0),dy=-Math.abs(y1-y0),sx=x0<x1?1:-1,sy=y0<y1?1:-1;let e=dx+dy;
  for(let i=0;i<600;i++){g.fillRect(x0,y0,1,1);if(x0===x1&&y0===y1)break;const e2=2*e;if(e2>=dy){e+=dy;x0+=sx}if(e2<=dx){e+=dx;y0+=sy}}
}
function sprite(rows,pal){
  const h=rows.length,w=rows[0].length,{c,g}=make(w,h);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const k=rows[y][x];if(pal[k]){g.fillStyle=pal[k];g.fillRect(x,y,1,1)}}
  const f=make(w,h);f.g.translate(w,0);f.g.scale(-1,1);f.g.drawImage(c,0,0);c.flip=f.c;return c;
}
const put=(g,s,x,y,flip)=>g.drawImage(flip?s.flip:s,Math.round(x),Math.round(y));
// rain is invisible at the top of a strip and fades in as it falls, so it never pops into existence
function rain(g,drops,dt,H,W,slant,rgb,a){
  const step=window.ncPerf&&ncPerf.tier>1?2:1;
  for(let i=0;i<drops.length;i+=step){const r=drops[i];r.y+=r.v*dt;r.x-=r.v*dt*slant;if(r.y>H||r.x<-2){r.y=-2-Math.random()*6;r.x=Math.random()*(W+H*slant)}
    const k=Math.min(1,Math.max(0,r.y/(H*.55)));if(k<=0)continue;g.fillStyle=`rgba(${rgb},${(a*k).toFixed(3)})`;g.fillRect(r.x|0,r.y|0,1,2)}
}
const GLOWS=new Map();
function glow(g,x,y,r,col){ // gradients are rendered once per size+colour, then stamped
  r=Math.round(r);const key=r+col;let sp=GLOWS.get(key);
  if(!sp){const m=make(r*2,r*2),gr=m.g.createRadialGradient(r,r,0,r,r,r);gr.addColorStop(0,col);gr.addColorStop(1,"rgba(0,0,0,0)");m.g.fillStyle=gr;m.g.fillRect(0,0,r*2,r*2);sp=m.c;GLOWS.set(key,sp)}
  g.drawImage(sp,Math.round(x-r),Math.round(y-r));
}
const hexA=(h,a)=>`rgba(${parseInt(h.slice(1,3),16)},${parseInt(h.slice(3,5),16)},${parseInt(h.slice(5,7),16)},${a})`;

/* ---------- sprites ---------- */
const HERO={K:"#161616",R:"#E1262D",B:"#1E4FD8",W:"#FFFFFF"};
const S={
  swing:sprite([
    ".....R....","..KRRKR...",".KRRRRK...",".KWRRWK...",".KRRRRK...","..KRRK....",".BRRRRB...",
    "BBRRRRBB..","..RRRR....","..BBBB....","..B..BB...",".RR....RR."],HERO),
  crouch:sprite([
    "...KRRK...","..KWRRWK..","..KRRRRK..","...KRRK...","..BRRRRB..",".BBRRRRBB.","BRRBBBBRRB","RR......RR"],HERO),
  pigeon:[sprite(["KG....","GGG...",".GGGGD","..O.O."],{K:"#2a2a33",G:"#8C93A8",D:"#5B6178",O:"#E8833A"}),
          sprite(["......","KG....","GGGGGD","..O.O."],{K:"#2a2a33",G:"#8C93A8",D:"#5B6178",O:"#E8833A"})],
  pigeonFly:[sprite(["G....G","GG..GG",".GGGG.","..GG.."],{G:"#8C93A8"}),sprite(["......","GGGGGG",".GGGG.","..GG.."],{G:"#8C93A8"})],
  cab:sprite(["...KKKKKK.....","..KWWKWWWK....",".KYYYYYYYYYYK.","KYYYYYYYYYYYYL","KYKKYYYYYKKYYK","..KK.....KK..."],{K:"#161616",W:"#9FD3FF",Y:"#FFD338",L:"#FFF6C8"}),
  spider:sprite(["K.K.K.K","KKKKKKK",".KRRRK.","KKRRRKK","K.KKK.K"],{K:"#161616",R:"#E1262D"}),
  gull:[sprite(["W...W",".W.W.","..W.."],{W:"#EDF3FF"}),sprite([".....","WWWWW","..W.."],{W:"#EDF3FF"})],
  av:sprite(["....KKKKKK......","..KCCKCCCCK.....",".KMMMMMMMMMMMK..","KMMMMMMMMMMMMMR.",".KK..........KK."],{K:"#05060B",C:"#00F0FF",M:"#2B3245",R:"#FF2A3D"}),
  avY:sprite(["....KKKKKK......","..KCCKCCCCK.....",".KYYYYYYYYYYYK..","KYYYYYYYYYYYYYR.",".KK..........KK."],{K:"#05060B",C:"#00F0FF",Y:"#FCEE0A",R:"#FF2A3D"}),
  drone:sprite(["K.....K","KKKKKKK",".KCKCK.","..KRK.."],{K:"#0C111C",C:"#00F0FF",R:"#FF2A3D"}),
  cat:[sprite([".K....K.",".KK..KK.",".KEKKEK.",".KKKKKK.","..KKKK..",".KKKKKK.","KKKKKKKK"],{K:"#05060B",E:"#FF2E88"}),
       sprite([".K....K.",".KK..KK.",".KKKKKK.",".KKKKKK.","..KKKK..",".KKKKKK.","KKKKKKKK"],{K:"#05060B"})],
  catY:[sprite([".K....K.",".KK..KK.",".KEKKEK.",".KKKKKK.","..KKKK..",".KKKKKK.","KKKKKKKK"],{K:"#05060B",E:"#FCEE0A"}),
        sprite([".K....K.",".KK..KK.",".KKKKKK.",".KKKKKK.","..KKKK..",".KKKKKK.","KKKKKKKK"],{K:"#05060B"})],
  bike:sprite(["....KKC.....","..KKPPKK....","KKKKKKKKKKY.",".KK.....KK.."],{K:"#05060B",C:"#00F0FF",P:"#FF2E88",Y:"#FCEE0A"}),
  runner:sprite(["..C..","KKKKK","KCCCK","KKKKK","K...K"],{K:"#0C111C",C:"#00F0FF"}),
};
function walker(col){return[sprite([".C.",".K.","KKK",".K.","K.K"],{K:col,C:"#00F0FF"}),sprite([".C.",".K.","KKK",".K.",".K."],{K:col,C:"#00F0FF"})]}


/* ---------- Hail Mary: original pixel art. The ships, the engineer and the astronaut are drawn from
   the novel's descriptions (a five-legged, eyeless, rock-shelled Eridian; a xenonite ship; the spin
   drive glowing at the Petrova frequency), not from any film design ---------- */
const ERI={K:"#2B241E",R:"#7A6A58",r:"#A89580",d:"#5A4D40"};
const H_S={
  shell:sprite(["...KKKKK...","..KrrRRRK..",".KrRRdRRRK.","KrRRRRRRdRK","KRRdRRRRRRK",".KKKKKKKKK."],ERI),
  hm:sprite([ // Hail Mary, nose to the right: spin drive, fuel tanks on the spine, the crew section up front
    "....KK....KKKK.......KKK......",
    "...KTTK..KTTTTK.....KWWWK.....",
    "KKKKTTKKKKTTTTKKKKKKWWWWWKK...",
    "DDLLLLLLLLLLLLLLLLLLWWAWWWWWKK",
    "KKKKTTKKKKTTTTKKKKKKWWWWWKK...",
    "...KTTK..KTTTTK.....KWWWK.....",
    "....KK....KKKK.......KKK......"],{K:"#1A1E26",T:"#C9A27A",L:"#9AA3B2",W:"#E9EDF3",A:"#FFB340",D:"#5B3A2E"}),
  blip:sprite([ // the Eridian ship: one faceted lump of xenonite
    "..........KKKKKKKKKK..............",
    "......KKKKxxxxxxxxxxKKKK..........",
    "...KKKxxxXXXXXXXXXXXXxxxKKKK......",
    "KKKxxXXXXXXKXXXXXKXXXXXXXXxxxKKK..",
    "DDXXXXXXXXXKXXXXXKXXXXXXXXXXXXXXKK",
    "KKKxxXXXXXXKXXXXXKXXXXXXXXxxxKKK..",
    "...KKKxxxXXXXXXXXXXXXxxxKKKK......",
    "......KKKKxxxxxxxxxxKKKK..........",
    "..........KKKKKKKKKK.............."],{K:"#241E19",X:"#6E6151",x:"#968672",D:"#4A2A22"}),
  beetle:sprite(["..KK.","KWWWK","..KK."],{K:"#1A1E26",W:"#D7DCE4"}),
  astro:[sprite(["..WWW..",".WGGGW.",".WGgGW.","PWWWWWW","PWWWWW.","PWWWWW.","..WWW..","..W.W..",".WW.WW."],{W:"#E8ECF2",G:"#C98A2E",g:"#FFD27A",P:"#9AA3B2"}),
         sprite(["..WWW..",".WGGGW.",".WGgGW.","PWWWWWW","PWWWWW.","PWWWWW.","..WWW..",".W..W..","WW..WW."],{W:"#E8ECF2",G:"#C98A2E",g:"#FFD27A",P:"#9AA3B2"})],
  grace:sprite([".HHH.",".HSS.",".SSS.","..S..","BBBBB","B.B.B","..B..",".P.P.",".P.P."],{H:"#5A3B22",S:"#E6B48F",B:"#3E6FA8",P:"#2B3242"}),
  note:sprite(["..AA","..A.","..A.","AAA.","AA.."],{A:"#FFB340"}),
};
// Rocky-style engineer, drawn live so the five legs can walk. x,y is the top-left of an 11x11 box
function eridian(g,x,y,t,walk,lift,reach=3){
  x=Math.round(x);y=Math.round(y);const bob=walk&&Math.sin(t*20)>0?1:0;put(g,H_S.shell,x,y+bob);
  for(let i=0;i<5;i++){
    const hx=x+1+i*2,hy=y+bob+5,sp=(i-2)*1.7,ph=t*10+i*2.5,sw=walk?Math.sin(ph)*1.5:0,up=walk&&Math.cos(ph)>.35?1:0;
    let fx=hx+sp+sw,fy=y+10-up,kx=hx+sp*.55,ky=hy+2;
    if(i===lift){fx=hx+sp+reach;fy=y+4-((t*8|0)%2);kx=hx+sp+reach*.66;ky=y+2}
    line(g,hx,hy,kx,ky,ERI.K);line(g,kx,ky,fx,fy,ERI.K);box(g,fx,fy,i<2?-2:2,1,ERI.r);
  }
}
window.ncPx={eridian,sprite,put,box,line,S:H_S}; // the Hail Mary sim reuses the engineer
function exhaust(g,x,y,len,t,dir){ // spin drive: white-hot at the bell, Petrova pink after
  for(let i=0;i<len;i++){const k=i/len,f=Math.sin(t*40+i)*.5+.5;if(k>.6&&f<.3)continue;
    g.fillStyle=k<.25?"#FFF4EA":k<.55?"#FFB0C0":`rgba(255,70,110,${(.9-k).toFixed(2)})`;g.fillRect(Math.round(x-dir*i),Math.round(y),1,1)}
}
function starfield(R,W,H,n){return Array.from({length:n},()=>({x:R()*W|0,y:R()*H|0,b:R(),ph:R()*6}))}
function stars(g,st,t){for(const s of st){const a=.25+.55*s.b*(.6+.4*Math.sin(t*1.7+s.ph));g.fillStyle=`rgba(235,240,255,${a.toFixed(2)})`;g.fillRect(s.x,s.y,1,1)}}
const BAYER=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
const hsh=(x,y)=>{let h=Math.imul(x,374761393)+Math.imul(y,668265263)|0;h=Math.imul(h^(h>>>13),1274126177);return((h^(h>>>16))>>>0)/4294967296};
function vn(x,y){const xi=Math.floor(x),yi=Math.floor(y),xf=x-xi,yf=y-yi,u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf),a=hsh(xi,yi),b=hsh(xi+1,yi),c=hsh(xi,yi+1),d=hsh(xi+1,yi+1);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v}
const fbm=(x,y)=>vn(x,y)*.55+vn(x*2.1+5,y*2.1)*.3+vn(x*4.7,y*4.7+9)*.15;
// a dithered planet lit from light=[lx,ly] (screen space, toward the light), seas, land and clouds from noise
function planet(g,cx,cy,r,W,H,pal,light,seed=1){
  let[lx,ly]=light;const lz=.45,ln=Math.hypot(lx,ly,lz);lx/=ln;ly/=ln;const lzn=lz/ln,sc=pal.sc||3;
  for(let y=Math.max(0,cy-r-2|0);y<Math.min(H,cy+r+2);y++)for(let x=Math.max(0,cx-r-2|0);x<Math.min(W,cx+r+2);x++){
    const dx=(x+.5-cx)/r,dy=(y+.5-cy)/r,d=Math.hypot(dx,dy);
    if(d>1){if((d-1)*r<1.3&&dx*lx+dy*ly>-.25)box(g,x,y,1,1,pal.rim);continue}
    const nz=Math.sqrt(1-d*d),l=Math.max(0,dx*lx+dy*ly+nz*lzn),th=BAYER[(y&3)*4+(x&3)]/16,k=sc/(.35+nz);
    const n=fbm(dx*k+seed*7,dy*k+seed*3),cl=fbm(dx*k*1.7+seed*11,dy*k*3.2+seed);
    const set=cl>.6?pal.cl:n>(pal.lv||.5)?pal.land:pal.sea,lev=Math.min(set.length-1,Math.floor(l*l*set.length*1.15+th*.85));
    box(g,x,y,1,1,set[Math.max(0,lev)]);
  }
}
const ADRIAN={sea:["#02100A","#063322","#0C5A3C","#178060"],land:["#06200E","#14501F","#2F8A33","#7BC64A"],cl:["#0B2A1C","#4E8E6E","#BFEFD0","#F2FFF6"],rim:"#8DFFD0",sc:2.6};
const EARTH={sea:["#020A1E","#0B2A66","#1D5BB8","#4F8FE0"],land:["#0A1A0A","#2E4A1E","#6C8A3A","#B9C58A"],cl:["#1A2236","#6A7A9A","#DCE6F5","#FFFFFF"],rim:"#9FD8FF",sc:2.2};
const SUN={sea:["#7A2E00","#C25A00","#FF9A1A","#FFE07A"],land:["#7A2E00","#C25A00","#FF9A1A","#FFE07A"],cl:["#9A4A00","#FFB03A","#FFE9A0","#FFFFFF"],rim:"#FFE7A0",lv:2};
const VENUS={sea:["#2A2214","#6B5A38","#B59E6E","#EADBB0"],land:["#2A2214","#6B5A38","#B59E6E","#EADBB0"],cl:["#3A3020","#8C7A54","#D9C99C","#FFF6DC"],rim:"#F4E7C3",lv:2,sc:1.6};
const HAIL={
  /* missions: the Hail Mary crossing, Beetles going home to Earth */
  voyage:{h:48,build(W,H,R){
    const{c,g}=make(W,H);planet(g,12,H*.7|0,7,W,H,EARTH,[.7,-.5],2);
    return{bg:c,st:starfield(R,W,H,W/5|0),beetles:[],next:3};
  },frame(g,s,t,dt,W,H){
    stars(g,s.st,t);g.drawImage(s.bg,0,0);
    const span=W+80,x=((t*9)%span)-40,y=H*.42+Math.sin(t*.8)*1.5;
    put(g,H_S.hm,x,y-3,false);exhaust(g,x-1,y,10,t,1);
    s.next-=dt;if(s.next<=0&&x>30&&x<W-20){s.beetles.push({x:x+10,y,vx:-14-Math.random()*6,vy:(Math.random()-.5)*4,a:0});s.next=6+Math.random()*5}
    for(const b of s.beetles){b.a+=dt;b.x+=b.vx*dt;b.y+=b.vy*dt;put(g,H_S.beetle,b.x,b.y-1,true);if((t*20|0)%2)box(g,b.x+5,b.y,1,1,"#FFB0C0")}
    s.beetles=s.beetles.filter(b=>b.x>-8&&b.a<30);
  }},
  /* tracker: the Petrova line, a red thread of Astrophage from the Sun to Venus, and an astronaut on a tether */
  petrova:{h:48,build(W,H,R){
    const{c,g}=make(W,H);
    planet(g,-2,H*.55|0,9,W,H,SUN,[0,0],4);
    planet(g,W-14,H*.5|0,6,W,H,VENUS,[-.9,-.2],5);
    const dots=Array.from({length:Math.min(260,W*.6|0)},()=>({u:R(),v:.015+R()*.03,o:(R()-.5)*(4+R()*6),ph:R()*6}));
    return{bg:c,st:starfield(R,W,H,W/6|0),dots};
  },frame(g,s,t,dt,W,H){
    stars(g,s.st,t);g.drawImage(s.bg,0,0);
    const x0=8,x1=W-18,y0=H*.55,y1=H*.5;
    for(const d of s.dots){d.u+=d.v*dt;if(d.u>1)d.u-=1;const x=x0+(x1-x0)*d.u,y=y0+(y1-y0)*d.u-Math.sin(d.u*Math.PI)*H*.18+d.o*(.4+Math.sin(d.u*Math.PI));
      const f=Math.sin(t*6+d.ph)*.5+.5;if(f<.15)continue;g.fillStyle=f>.8?"#FF8FA8":`rgba(255,59,92,${(.35+f*.6).toFixed(2)})`;g.fillRect(x|0,y|0,1,1)}
    const ax=W*.42+Math.sin(t*.3)*W*.08,ay=H*.2+Math.sin(t*.7)*2;line(g,W*.36,-2,ax+3,ay+4,"rgba(200,206,216,.55)");
    put(g,H_S.astro[(t*1.2|0)%2],ax,ay,Math.sin(t*.3)<0);
  }},
  /* projects: the tunnel between the ships, cut away. Grace on the left, the engineer on the right,
     a xenonite wall with a clear window between them */
  tunnel:{h:56,build(W,H,R){
    const{c,g}=make(W,H),top=14,bot=H-6,mid=W*.5|0;
    for(let x=0;x<W;x++){const rough=R()<.3?1:0;box(g,x,top-3-rough,1,3+rough,R()<.5?"#6E6151":"#5A4D40");box(g,x,bot,1,3+(R()<.3?1:0),R()<.5?"#6E6151":"#5A4D40")}
    box(g,0,top,mid,bot-top,"#101924");box(g,mid,top,W-mid,bot-top,"#22180F");
    for(let x=0;x<mid;x+=14)box(g,x+4,top+2,6,1,"rgba(159,216,255,.25)");
    for(let i=0;i<W/8;i++)box(g,mid+R()*(W-mid),top+R()*(bot-top),1,1,"rgba(255,180,90,.18)"); // ammonia haze
    box(g,mid-2,top,4,bot-top,"#5A4D40");box(g,mid-1,top+8,2,10,"rgba(159,216,255,.55)");box(g,mid-2,top+7,4,1,"#9FD8FF");box(g,mid-2,top+18,4,1,"#9FD8FF");
    box(g,8,bot-5,14,5,"#2B3445");box(g,10,bot-7,3,2,"#FFB340");box(g,W-24,bot-4,12,4,"#4A3A2A");
    return{bg:c,st:starfield(R,W,top-4,W/9|0),top,bot,mid,rx:W-30,dir:-1,wait:0,notes:[]};
  },frame(g,s,t,dt,W,H){
    stars(g,s.st,t);g.drawImage(s.bg,0,0);
    const at=s.rx<=s.mid+4;
    if(s.wait>0){s.wait-=dt;if(s.wait<=0){s.dir=1}}
    else{s.rx+=s.dir*10*dt;if(s.rx<=s.mid+4&&s.dir<0){s.rx=s.mid+4;s.wait=3.2;s.notes.push({x:s.mid+8,y:s.top+2,a:0})}if(s.rx>W-24){s.dir=-1}}
    eridian(g,s.rx,s.bot-11,t,s.wait<=0,at&&s.wait>0?0:-1);
    const gx=s.mid-12+(at?3:0),gy=s.bot-12+Math.round(Math.sin(t*1.6)*1.2);put(g,H_S.grace,gx,gy,false);
    if(at&&s.wait>0){box(g,gx+5,gy+4,2,1,"#E6B48F");if(s.wait<2.6&&s.wait>2.2){box(g,s.mid-1,gy+3,2,2,"#FFFFFF")}}
    for(const n of s.notes){n.a+=dt;n.y-=dt*4;n.x+=Math.sin(n.a*4)*.3;if(n.a<2.4)put(g,H_S.note,n.x,n.y,false)}
    s.notes=s.notes.filter(n=>n.a<2.4);if(!at&&Math.random()<dt*.25)s.notes.push({x:s.rx+3,y:s.bot-16,a:0});
  }},
  /* contact: Adrian, the green planet, and the two ships flying in formation. The alien ship copies every move */
  adrian:{h:56,build(W,H,R){
    const{c,g}=make(W,H),r=Math.max(90,W*.55|0);planet(g,W*.55|0,H+r-24,r,W,H,ADRIAN,[-.5,-.9],3);
    return{bg:c,st:starfield(R,W,H-8,W/6|0)};
  },frame(g,s,t,dt,W,H){
    stars(g,s.st,t);g.drawImage(s.bg,0,0);
    const span=W+120,x=W+60-((t*7)%span),wob=u=>Math.sin(u*1.3)*3+Math.sin(u*.47)*2;
    put(g,H_S.hm,x,H*.22+wob(t),true);exhaust(g,x+30,H*.22+wob(t)+3,7,t,-1);
    put(g,H_S.blip,x+44,H*.3+wob(t-.9),true);exhaust(g,x+78,H*.3+wob(t-.9)+4,6,t+1,-1);
  }},
};

/* ---------- scenes: build() paints the still layer once, frame() draws the moving parts ---------- */
const SPIDER={
  /* missions: comic rooftops, water towers, a street with cabs, pigeons, and a web-slinger now and then */
  rooftops:{h:56,build(W,H,R){
    const{c,g}=make(W,H),base=H-6,ledges=[],SPIRE=3,anch=[];
    for(let x=-4;x<W;){const w=8+R()*14,h=14+R()*22;box(g,x,base-h,w,h+6,"rgba(8,18,70,.35)");x+=w+1}
    // skyscrapers with a spire tip at the same height: the web anchors
    for(let x=14+R()*16;x<W-6;x+=40+R()*10){
      const w=8+(R()*4|0),top=SPIRE+5+(R()*3|0),cx=Math.round(x);
      box(g,cx-w/2-1,top,w+2,base-top+6,"#161616");box(g,cx-w/2,top+1,w,base-top+5,R()<.5?"#3B4A7A":"#5B4E7A");
      for(let y=top+3;y<base;y+=3)for(let wx=cx-w/2+1;wx<cx+w/2-1;wx+=2)if(R()<.35)box(g,wx,y,1,1,"#FFE9A8");
      box(g,cx-2,top-2,4,2,"#161616");box(g,cx,SPIRE,1,top-SPIRE,"#161616");anch.push(cx)}
    const facades=["#C8343B","#E8833A","#3C8C78","#4F5F86","#F2C14E","#8A5A3B"];
    for(let x=-6;x<W;){
      const w=14+R()*22|0,h=8+R()*14|0,top=base-h,col=facades[R()*facades.length|0];
      box(g,x,top,w,h+6,"#161616");box(g,x+1,top+1,w-2,h+5,col);
      for(let y=top+3;y<base-1;y+=4)for(let wx=x+3;wx<x+w-3;wx+=3)box(g,wx,y,1,2,R()<.3?"#FFE9A8":"rgba(20,30,70,.65)");
      if(R()<.4){const tx=x+3+R()*(w-9);box(g,tx,top-5,5,4,"#8A5A3B");box(g,tx-1,top-6,7,1,"#5C3B27");box(g,tx+1,top-1,1,1,"#161616");box(g,tx+3,top-1,1,1,"#161616")}
      else if(R()<.5)box(g,x+w*.6,top-6,1,6,"#161616");
      if(R()<.35)for(let y=top+3;y<base-2;y+=5){box(g,x+w-4,y,3,1,"#161616")}
      ledges.push({x:x+2+R()*(w-8),y:top});x+=w+(R()*3|0);
    }
    box(g,0,base,W,1,"#3A3A46");box(g,0,base+1,W,5,"#1B1B22");for(let x=0;x<W;x+=12)box(g,x,base+3,5,1,"#FFD338");
    const pig=[];for(let i=0;i<Math.min(6,ledges.length/4|0);i++){const l=ledges[(R()*ledges.length)|0];pig.push({x:l.x,y:l.y-4,ph:R()*6,fly:0})}
    return{bg:c,base,pig,anch,ay:SPIRE,cabs:Array.from({length:Math.max(2,W/90|0)},()=>({x:R()*W,v:(18+R()*20)*(R()<.5?-1:1)})),hero:null,next:2+R()*4};
  },frame(g,s,t,dt,W,H){
    g.drawImage(s.bg,0,0);
    for(const c of s.cabs){c.x+=c.v*dt;if(c.x>W+20)c.x=-20;if(c.x<-20)c.x=W+20;put(g,S.cab,c.x,s.base-5,c.v<0)}
    for(const p of s.pig){
      if(p.fly){p.fly+=dt;put(g,S.pigeonFly[(t*8|0)%2],p.x+p.fly*30,p.y-p.fly*18,false);if(p.fly>4)p.fly=0}
      else{put(g,S.pigeon[(Math.sin(t*3+p.ph)>.6)?1:0],p.x,p.y,p.ph>3);if(s.hero&&Math.abs(s.hero.x-p.x)<12)p.fly=.01}
    }
    s.next-=dt;
    if(!s.hero&&s.next<=0&&s.anch.length){const dir=Math.random()<.5?1:-1,a=[-24,...s.anch,W+24];s.hero={dir,list:dir>0?a:a.reverse(),j:0,u:0,x:-99}}
    if(s.hero){ // a pendulum under one spire, let go halfway to the next, grab that one
      const h=s.hero,L=28,list=h.list,n=list.length,mid=j=>j<0?list[0]-h.dir*22:j>=n-1?list[n-1]+h.dir*22:(list[j]+list[j+1])/2;
      h.u+=dt/.8;if(h.u>=1){h.u-=1;h.j++}
      if(h.j>=n){s.hero=null;s.next=7+Math.random()*7}
      else{const a=list[h.j],cl=v=>Math.max(-1,Math.min(1,v)),t0=Math.asin(cl((mid(h.j-1)-a)/L)),t1=Math.asin(cl((mid(h.j)-a)/L)),
        th=t0+(t1-t0)*(1-Math.cos(Math.PI*h.u))/2,px=a+L*Math.sin(th),py=s.ay+L*Math.cos(th);
        h.x=px;line(g,px,py,a,s.ay,"rgba(255,255,255,.95)");put(g,S.swing,px-(h.dir<0?4:5),py,h.dir<0)}}
  }},
  /* tracker: a suspension bridge over the river, boats, cars, gulls, twinkling stars */
  bridge:{h:56,build(W,H,R){
    const{c,g}=make(W,H),deck=H-20,water=H-13;
    const stars=[];for(let i=0;i<W/6;i++)stars.push({x:R()*W,y:R()*(H-26),ph:R()*6});
    for(let x=-4;x<W;){const w=6+R()*12,h=6+R()*16;box(g,x,water-h,w,h,"#1A2E73");for(let y=water-h+2;y<water-1;y+=3)if(R()<.5)box(g,x+1+R()*(w-2),y,1,1,"#FFD338");x+=w}
    box(g,0,water,W,H-water,"#0A2A6A");
    const t1=W*.22,t2=W*.68,top=deck-30;
    for(const tx of[t1,t2]){box(g,tx-3,top,7,H-top,"#5B6A8F");box(g,tx-3,top,7,1,"#8C9AC0");box(g,tx-2,top+6,2,6,"#0B1640");box(g,tx+1,top+6,2,6,"#0B1640");box(g,tx-2,top+16,2,6,"#0B1640");box(g,tx+1,top+16,2,6,"#0B1640")}
    const cab=(a,b,sag)=>{for(let x=Math.max(0,Math.min(a,b));x<=Math.min(W,Math.max(a,b));x++){const u=(x-a)/(b-a),y=top+1+sag*4*u*(1-u);box(g,x,y,1,1,"#C3CCE6");if((x|0)%4===0)box(g,x,y,1,deck-y,"rgba(195,204,230,.45)")}};
    cab(t1,t2,24);
    for(let x=0;x<=t1;x++){const u=x/t1,y=top+1+(deck-top-2)*(1-u)*(1-u);box(g,x,y,1,1,"#C3CCE6");if(x%4===0)box(g,x,y,1,deck-y,"rgba(195,204,230,.45)")}
    for(let x=t2;x<=W;x++){const u=(x-t2)/(W-t2),y=top+1+(deck-top-2)*u*u;box(g,x,y,1,1,"#C3CCE6");if((x|0)%4===0)box(g,x,y,1,deck-y,"rgba(195,204,230,.45)")}
    box(g,0,deck,W,3,"#2B2B3A");box(g,0,deck,W,1,"#8C9AC0");
    return{bg:c,deck,water,stars,cars:Array.from({length:Math.max(3,W/60|0)},()=>({x:R()*W,v:(14+R()*16)*(R()<.5?-1:1)})),
      boats:[{x:R()*W,v:6},{x:R()*W,v:-4}],gulls:[{x:R()*W,y:6+R()*10,v:10},{x:R()*W,y:4+R()*8,v:-8}]};
  },frame(g,s,t,dt,W,H){
    g.drawImage(s.bg,0,0);
    for(const st of s.stars)if(Math.sin(t*2+st.ph)>.3)box(g,st.x,st.y,1,1,"rgba(255,255,255,.8)");
    for(const c of s.cars){c.x+=c.v*dt;if(c.x>W+4)c.x=-4;if(c.x<-4)c.x=W+4;box(g,c.x,s.deck+1,2,1,c.v>0?"#FFF6C8":"#FF5A5A")}
    for(const b of s.boats){b.x+=b.v*dt;if(b.x>W+14)b.x=-14;if(b.x<-14)b.x=W+14;const y=s.water+3;box(g,b.x,y,10,2,"#E8E3D3");box(g,b.x+3,y-2,4,2,"#E1262D");box(g,b.x+(b.v>0?-4:10),y+1,4,1,"rgba(255,255,255,.5)")}
    for(let i=0;i<W/14;i++){const x=(i*14+t*8)%W;box(g,x,s.water+2+(i%4)*2,3,1,"rgba(160,200,255,.35)")}
    for(const q of s.gulls){q.x+=q.v*dt;if(q.x>W+6)q.x=-6;if(q.x<-6)q.x=W+6;put(g,S.gull[(t*5|0)%2],q.x,q.y+Math.sin(t*2+q.x)*1.5,q.v<0)}
  }},
  /* projects: the street, and under it the subway (a Terraria-style cross-section) */
  subway:{h:80,build(W,H,R){
    const{c,g}=make(W,H),street=32,tun=50,rail=72;
    const facades=["#C8343B","#E8833A","#3C8C78","#4F5F86","#F2C14E"];
    for(let x=-4;x<W;){const w=20+R()*26|0,col=facades[R()*facades.length|0];box(g,x,4,w,street-4,"#161616");box(g,x+1,5,w-2,street-5,col);
      for(let i=0;i<w-2;i+=2)box(g,x+1+i,14,2,3,i%4?"#FFFFFF":"#E1262D");box(g,x+3,18,w-6,8,"#FFE9A8");box(g,x+3,18,w-6,1,"#161616");x+=w}
    box(g,0,street,W,2,"#8C8C99");box(g,0,street+2,W,6,"#1B1B22");for(let x=0;x<W;x+=12)box(g,x,street+5,5,1,"#FFD338");
    box(g,0,street+8,W,H-street-8,"#5B4A3A");
    for(let i=0;i<W*3;i++)box(g,R()*W,street+9+R()*(H-street-9),1,1,R()<.5?"#4A3B2E":"#6E5A47");
    box(g,0,street+11,W,3,"#3C8C78");for(let x=8;x<W;x+=40)box(g,x,street+10,3,5,"#2A6E5E");
    box(g,0,tun,W,rail-tun+4,"#17171F");box(g,0,tun,W,1,"#3A3A46");box(g,0,rail,W,1,"#8C8C99");box(g,0,rail+2,W,1,"#8C8C99");
    for(let x=0;x<W;x+=4)box(g,x,rail+1,2,1,"#5B4A3A");
    const lamps=[];for(let x=20;x<W;x+=56){lamps.push(x);box(g,x,tun+1,3,1,"#FFE9A8")}
    const dark=make(W,H);dark.g.fillStyle="rgba(5,4,10,.55)";dark.g.fillRect(0,street+8,W,H);
    dark.g.globalCompositeOperation="destination-out";for(const x of lamps)glow(dark.g,x+1,tun+6,18,"rgba(0,0,0,.9)");
    g.drawImage(dark.c,0,0);for(const x of lamps)glow(g,x+1,tun+4,12,"rgba(255,220,140,.18)");
    return{bg:c,street,tun,rail,train:null,next:1.5,cabs:[{x:R()*W,v:24},{x:R()*W,v:-20}],rats:[{x:R()*W,v:9}]};
  },frame(g,s,t,dt,W,H){
    g.drawImage(s.bg,0,0);
    for(const c of s.cabs){c.x+=c.v*dt;if(c.x>W+20)c.x=-20;if(c.x<-20)c.x=W+20;put(g,S.cab,c.x,s.street+1,c.v<0)}
    for(const r of s.rats){r.x+=r.v*dt;if(r.x>W+4)r.x=-4;box(g,r.x,s.street+10,3,1,"#2a2a33");box(g,r.x+3,s.street+10,1,1,"#C8A0A0")}
    s.next-=dt;if(s.train===null&&s.next<=0)s.train=-110;
    if(s.train!==null){s.train+=70*dt;
      for(let k=0;k<3;k++){const x=s.train+k*36,y=s.tun+6;box(g,x,y,34,s.rail-y,"#161616");box(g,x+1,y+1,32,s.rail-y-2,"#B8BFC8");box(g,x+1,y+4,32,1,"#E1262D");
        for(let wx=x+3;wx<x+31;wx+=5)box(g,wx,y+6,3,4,"#FFE9A8");box(g,x+3,s.rail-2,4,2,"#161616");box(g,x+27,s.rail-2,4,2,"#161616")}
      glow(g,s.train+108,s.tun+12,14,"rgba(255,240,180,.35)");
      if(s.train>W+10){s.train=null;s.next=5+Math.random()*4}}
  }},
  /* contact: night rooftops in red, the moon, a blinking antenna, and our hero crouched on a ledge */
  night:{h:56,build(W,H,R){
    const{c,g}=make(W,H);
    for(let x=-4;x<W;){const w=10+R()*18,h=14+R()*26;box(g,x,H-h,w,h,"rgba(40,6,10,.45)");x+=w}
    for(let x=-4;x<W;){const w=16+R()*24|0,h=8+R()*20|0;box(g,x,H-h,w,h,"#1A0507");for(let y=H-h+3;y<H;y+=4)for(let wx=x+3;wx<x+w-2;wx+=3)if(R()<.2)box(g,wx,y,1,2,"#FFD338");x+=w}
    const mx=W*.12;box(g,mx-4,6,9,9,"#F5EFD8");box(g,mx-5,8,11,5,"#F5EFD8");box(g,mx+1,8,2,2,"#D8CFB0");
    const lx=W*.84;box(g,lx-14,H-24,40,24,"#120304");box(g,lx-16,H-25,44,2,"#3A0A0F");
    const ant=W*.4;box(g,ant,H-40,1,16,"#120304");box(g,ant-2,H-36,5,1,"#120304");
    return{bg:c,lx,ant,ledge:H-25,pig:[{x:lx+14,ph:1},{x:lx+20,ph:3}]};
  },frame(g,s,t,dt,W,H){
    g.drawImage(s.bg,0,0);
    if((t%1.6)<.8)box(g,s.ant,H-41,1,1,"#FF3B3B");
    put(g,S.crouch,s.lx,s.ledge-8,false);
    for(const p of s.pig)put(g,S.pigeon[(Math.sin(t*3+p.ph)>.6)?1:0],p.x,s.ledge-4,true);
  }},
};

const CYBER={
  /* gigs: megablocks, neon, flying AVs with light trails, rain */
  mega:{h:60,build(W,H,R){
    const{c,g}=make(W,H),signs=[],wins=[];
    for(let x=-4;x<W;){const w=10+R()*18,h=24+R()*30;box(g,x,H-h,w,h,"#0E3B43");x+=w+1}
    for(let x=-6;x<W;){const w=18+R()*26|0,h=16+R()*30|0,top=H-h;box(g,x,top,w,h,"#0C111C");box(g,x,top,w,1,"#1E2A3A");
      for(let y=top+3;y<H-2;y+=3)for(let wx=x+2;wx<x+w-2;wx+=3){const k=R();if(k<.1){box(g,wx,y,2,1,"#FCEE0A");wins.push({x:wx,y,ph:R()*6})}else if(k<.25)box(g,wx,y,2,1,"rgba(0,240,255,.45)")}
      if(R()<.5)signs.push({x:x+2,y:top+4+R()*Math.max(1,h-16),w:Math.min(w-4,16),col:["#FF2E88","#00F0FF","#FCEE0A","#FF2A3D"][R()*4|0],txt:["バー","ラーメン","NC77","ネオン","OPEN","ホテル"][R()*6|0],ph:R()*6});
      x+=w+(R()*3|0)}
    box(g,0,H-3,W,3,"#05060B");for(let x=0;x<W;x+=10)box(g,x,H-2,5,1,"#FCEE0A");
    const rain=Array.from({length:W/3|0},()=>({x:R()*W,y:R()*H,v:40+R()*30}));
    return{bg:c,signs,wins,rain,avs:[{x:R()*W,y:8,v:34,s:S.av},{x:R()*W,y:18,v:-26,s:S.avY},{x:R()*W,y:28,v:44,s:S.av}]};
  },frame(g,s,t,dt,W,H){
    g.drawImage(s.bg,0,0);
    for(const w of s.wins)if(Math.sin(t*.9+w.ph)>.95)box(g,w.x,w.y,2,1,"#05060B");
    g.font="7px monospace";g.textBaseline="top";
    for(const n of s.signs){const off=Math.sin(t*6+n.ph)>.96;box(g,n.x-1,n.y-1,n.w+2,9,"#05060B");box(g,n.x-1,n.y-1,n.w+2,1,off?"#222":n.col);box(g,n.x-1,n.y+7,n.w+2,1,off?"#222":n.col);
      if(!off){glow(g,n.x+n.w/2,n.y+4,10,hexA(n.col,.25));g.fillStyle=n.col;g.fillText(n.txt,n.x,n.y,n.w)}}
    for(const a of s.avs){a.x+=a.v*dt;if(a.x>W+20)a.x=-20;if(a.x<-20)a.x=W+20;const back=a.v>0?-14:16;
      for(let i=0;i<14;i++)box(g,a.x+back+(a.v>0?-i:i),a.y+3,1,1,`rgba(255,42,61,${(.5-i*.035).toFixed(2)})`);put(g,a.s,a.x,a.y,a.v<0)}
    rain(g,s.rain,dt,H,W,.25,"0,240,255",.5);
  }},
  /* trace: badlands highway, wind turbines, a biker, the city glowing on the horizon */
  badlands:{h:56,build(W,H,R){
    const{c,g}=make(W,H),road=H-9;
    const stars=[];for(let i=0;i<W/7;i++)stars.push({x:R()*W,y:R()*(H-28),ph:R()*6});
    glow(g,W*.1,H-16,W*.25,"rgba(252,238,10,.16)");
    for(let x=0;x<W*.24;){const w=3+R()*5,h=10+R()*26;box(g,x,H-14-h,w,h,"#2A2A10");if(R()<.4)box(g,x+1,H-14-h+2,1,1,"#FCEE0A");x+=w+1}
    for(let x=W*.3;x<W;){const w=20+R()*40,h=4+R()*10;box(g,x,H-14-h,w,h,"#3A1A12");box(g,x+3,H-14-h-2,w-6,2,"#3A1A12");x+=w+R()*20}
    box(g,0,H-14,W,14,"#4A2214");for(let i=0;i<W;i++)if(R()<.3)box(g,i,H-14+R()*14,1,1,"#5E2C1A");
    box(g,0,road,W,4,"#0C0C10");for(let x=0;x<W;x+=10)box(g,x,road+2,5,1,"#FCEE0A");
    const bx=W*.55;box(g,bx,H-34,1,20,"#0C111C");box(g,bx+30,H-34,1,20,"#0C111C");box(g,bx-1,H-42,33,9,"#05060B");
    return{bg:c,road,stars,bb:{x:bx,y:H-42},turb:[W*.42,W*.74,W*.9].map(x=>({x,y:H-34,ph:R()*6})),bike:{x:W+10,v:-52},dust:[]};
  },frame(g,s,t,dt,W,H){
    g.drawImage(s.bg,0,0);
    for(const st of s.stars)if(Math.sin(t*1.5+st.ph)>.2)box(g,st.x,st.y,1,1,"rgba(232,241,242,.7)");
    for(const u of s.turb){box(g,u.x,u.y,1,20,"#8FA3AD");const a=t*1.8+u.ph;for(let k=0;k<3;k++){const b=a+k*2.094;line(g,u.x,u.y,u.x+Math.cos(b)*8,u.y+Math.sin(b)*8,"#8FA3AD")}if((t%1.4)<.7)box(g,u.x,u.y,1,1,"#FF2A3D")}
    const on=Math.sin(t*5)>-.85;g.font="7px monospace";g.textBaseline="top";g.fillStyle=on?"#FF2E88":"#3a1020";g.fillText("NC-77 ✦ ネオン",s.bb.x+1,s.bb.y+1,31);
    const b=s.bike;b.x+=b.v*dt;if(b.x<-30){b.x=W+30+Math.random()*80}
    glow(g,b.x-2,s.road,12,"rgba(252,238,10,.3)");put(g,S.bike,b.x,s.road-4,true);
    if(Math.random()<.6)s.dust.push({x:b.x+12,y:s.road-1,l:1});for(const d of s.dust){d.x+=6*dt;d.y-=3*dt;d.l-=dt*1.4;if(d.l>0)box(g,d.x,d.y,1,1,`rgba(160,110,80,${d.l.toFixed(2)})`)}s.dust=s.dust.filter(d=>d.l>0);
  }},
  /* builds: the street, and under it the undercity: data cables, the metro, a netrunner den */
  under:{h:80,build(W,H,R){
    const{c,g}=make(W,H),street=30,tun=50,rail=72,den=W-92;
    for(let x=-4;x<W;){const w=18+R()*24|0;box(g,x,2,w,street-2,"#0C111C");const col=["#FF2E88","#00F0FF","#FCEE0A"][R()*3|0];box(g,x+3,8,w-6,1,col);box(g,x+3,16,w-6,10,"rgba(0,240,255,.12)");box(g,x+3,16,w-6,1,col);x+=w+2}
    box(g,0,street,W,2,"#1E2A3A");box(g,0,street+2,W,4,"#05060B");for(let x=0;x<W;x+=10)box(g,x,street+3,5,1,"#FCEE0A");
    box(g,0,street+6,W,H,"#1A1D24");for(let i=0;i<W*2;i++)box(g,R()*W,street+7+R()*(H-street-7),1,1,R()<.5?"#14171D":"#232833");
    for(let k=0;k<3;k++)box(g,0,street+9+k*2,W,1,["#0E3B43","#3A1030","#3A3A10"][k]);
    box(g,0,tun,den-4,rail-tun+4,"#0A0C11");box(g,0,rail,den-4,1,"#8FA3AD");box(g,0,rail+2,den-4,1,"#8FA3AD");
    for(let x=14;x<den-10;x+=48)box(g,x,tun+1,4,1,"#00F0FF");
    box(g,den,tun-2,88,H-tun+2,"#0C111C");box(g,den,tun-2,88,1,"#FCEE0A");box(g,den+2,tun,84,H-tun-2,"#10161F");
    const leds=[];for(let r=0;r<4;r++){const rx=den+6+r*12;box(g,rx,tun+4,9,22,"#05060B");for(let y=tun+6;y<tun+25;y+=3)leds.push({x:rx+2+((R()*5)|0),y,ph:R()*6,col:R()<.5?"#00F0FF":"#FF2E88"})}
    box(g,den+56,tun+10,22,12,"#05060B");box(g,den+57,tun+11,20,10,"#0E3B43");
    const dark=make(W,H);dark.g.fillStyle="rgba(0,0,4,.5)";dark.g.fillRect(0,street+6,W,H);dark.g.globalCompositeOperation="destination-out";glow(dark.g,den+66,tun+16,26,"rgba(0,0,0,.9)");g.drawImage(dark.c,0,0);
    return{bg:c,street,tun,rail,den,leds,train:null,next:1,packets:[0,1,2].map(k=>({x:R()*W,y:street+9+k*2,v:(60+R()*40)*(k%2?-1:1),col:["#00F0FF","#FF2E88","#FCEE0A"][k]})),
      peds:Array.from({length:Math.max(2,W/120|0)},()=>({x:R()*W,v:(5+R()*6)*(R()<.5?-1:1),s:walker(["#FF2E88","#FCEE0A","#8FA3AD"][R()*3|0])}))};
  },frame(g,s,t,dt,W,H){
    g.drawImage(s.bg,0,0);
    for(const p of s.peds){p.x+=p.v*dt;if(p.x>W+4)p.x=-4;if(p.x<-4)p.x=W+4;put(g,p.s[(t*4|0)%2],p.x,s.street-5,p.v<0)}
    for(const p of s.packets){p.x+=p.v*dt;if(p.x>W)p.x=0;if(p.x<0)p.x=W;box(g,p.x,p.y,4,1,p.col)}
    for(const l of s.leds)box(g,l.x,l.y,1,1,Math.sin(t*4+l.ph)>0?l.col:"#05060B");
    put(g,S.runner,s.den+64,s.tun+20,false);glow(g,s.den+66,s.tun+16,12,`rgba(0,240,255,${(Math.round((.18+.08*Math.sin(t*3))*20)/20).toFixed(2)})`);
    s.next-=dt;if(s.train===null&&s.next<=0)s.train=-120;
    if(s.train!==null){s.train+=80*dt;
      for(let k=0;k<3;k++){const x=s.train+k*38,y=s.tun+6;if(x>s.den-40)continue;box(g,x,y,36,s.rail-y,"#05060B");box(g,x+1,y+1,34,s.rail-y-2,"#FCEE0A");
        for(let i=0;i<34;i+=6)box(g,x+1+i,y+1,3,2,"#05060B");for(let wx=x+3;wx<x+33;wx+=5)box(g,wx,y+6,3,4,"#00F0FF")}
      if(s.train>s.den+20){s.train=null;s.next=4+Math.random()*4}}
  }},
  /* contact: black rooftops on hazard yellow, neon OPEN sign, a cat, a drone, rain */
  roof:{h:56,build(W,H,R){
    const{c,g}=make(W,H);
    for(let x=-4;x<W;){const w=8+R()*16,h=16+R()*30;box(g,x,H-h,w,h,"rgba(0,0,0,.28)");x+=w+1}
    for(let x=-4;x<W;){const w=24+R()*30|0,h=8+R()*14|0;box(g,x,H-h,w,h,"#05060B");if(R()<.6){box(g,x+4,H-h-5,8,5,"#05060B");box(g,x+5,H-h-4,6,1,"#3a3a10")}if(R()<.4)box(g,x+w-6,H-h-10,1,10,"#05060B");x+=w}
    const sx=W*.7;box(g,sx,H-34,1,12,"#05060B");box(g,sx+22,H-34,1,12,"#05060B");
    const cx=W*.22;box(g,cx-2,H-22,14,8,"#05060B");
    return{bg:c,sign:{x:sx-2,y:H-44},cat:{x:cx,y:H-29},drone:{x:W*.45,y:10},rain:Array.from({length:W/4|0},()=>({x:R()*W,y:R()*H,v:50+R()*30}))};
  },frame(g,s,t,dt,W,H){
    g.drawImage(s.bg,0,0);
    const on=(t%3)<2.6||((t*10)|0)%2;box(g,s.sign.x,s.sign.y,27,10,"#05060B");g.font="8px monospace";g.textBaseline="top";g.fillStyle=on?"#FF2E88":"#40122A";g.fillText("OPEN",s.sign.x+3,s.sign.y+1,22);
    if(on)glow(g,s.sign.x+13,s.sign.y+5,16,"rgba(255,46,136,.25)");
    put(g,S.cat[(t%4)<3.85?0:1],s.cat.x,s.cat.y,false);box(g,s.cat.x-2+((Math.sin(t*2)>0)?0:1),s.cat.y+5,2,1,"#05060B");
    const dx=s.drone.x+Math.sin(t*.7)*W*.18,dy=s.drone.y+Math.sin(t*2.1)*2;put(g,S.drone,dx,dy,false);if((t%1)<.5)box(g,dx+3,dy+3,1,1,"#FF2A3D");
    rain(g,s.rain,dt,H,W,.2,"0,0,0",.5);
  }},
};


/* ---------- Overworld: side-view block strips built from the portfolio's procedural texture atlas ---------- */
const ATL_NAMES="grass_side,grass_top,dirt,stone,sand,water,planks,log,leaves,leaves_dark,cobble,snow,cactus,redsand,terra_a,terra_b,terra_c,terra_d,asphalt,amber_glow,copper,black".split(",");
const ATL=new Image();let atlWant=false;
function atlas(cb){if(ATL.complete&&ATL.naturalWidth)return true;if(!atlWant){atlWant=true;ATL.onload=cb;ATL.src="assets/img/craft/atlas.png"}return false}
const T=(g,n,x,y,w=16,h=16)=>g.drawImage(ATL,ATL_NAMES.indexOf(n)*16,0,16,16,Math.round(x),Math.round(y),w,h);
const MC_S={
  sheep:sprite(["...WWWWWWW....","..WWWWWWWWWW.GG",".WWWWWWWWWWWGFG",".WWWWWWWWWWWGEG",".WWWWWWWWWWW.GG","..WWWWWWWWW....","..GG.GG.GG.GG..","..DD.DD.DD.DD.."],{W:"#EDEDED",G:"#B9A88F",F:"#D8C7AE",E:"#2B2B2B",D:"#5B4A3A"}),
  pig:sprite(["..PPPPPPPPPP..",".PPPPPPPPPPPPN",".PPPPPPPPPPPEN",".PPPPPPPPPPPPN",".PPPPPPPPPPPP.","..PP.PP..PP.PP","..DD.DD..DD.DD"],{P:"#F0A3A3",N:"#E07C86",E:"#2B2B2B",D:"#B86C74"}),
  chicken:sprite(["....RR..","...WWW..","...WEWY.","...WWWR.","WWWWWWW.","WWWWWWW.",".WWWWW..","..Y..Y..","..YY.YY."],{W:"#F4F4F4",R:"#D8362C",E:"#2B2B2B",Y:"#F2B33A"}),
  cat:sprite([".O....O...",".OO..OO...",".OEOOEO...",".OOOOOO..O",".OOOOOO.O.","OOOOOOOOO.","O.O..O.O.."],{O:"#E0913A",E:"#2E6B1A"}),
  rover:sprite(["............A.....","............A.....","..GGGGGGGGGGGGG...","..GBGGGGGGGGGBG.RR","..GGGGGGGGGGGGGRR.","...KK....KK...KK..","..KHHK..KHHK.KHHK.","...KK....KK...KK.."],{A:"#C8C8C8",G:"#9DA3AD",B:"#2E6FD8",R:"#D8362C",K:"#1B1B1B",H:"#6B6B6B"}),
  mother:sprite(["............OO","..WWWWWWWWWWWO","OWWWWWWWWWWWW.","..OOOOOO......"],{W:"#F2F2F2",O:"#E8792B"}),
  drone:sprite([".......M","BBBBBBBM","..BBB..."],{B:"#2E6FD8",M:"#D84AD8"}),
  cart:sprite(["KGGGGGGGGGGK","KGHHHHHHHHGK","KGGGGGGGGGGK",".KK......KK."],{K:"#2B2B2B",G:"#8B8B8B",H:"#5A5A5A"}),
  torch:sprite([".Y.","YOY",".O.",".B.",".B.",".B."],{Y:"#FFE070",O:"#FF8A1E",B:"#7A5233"}),
  weed:sprite([".T.T.","TTTTT","T.T.T","TTTTT",".T.T."],{T:"#A07A3E"}),
};
const MCAV=[new Image(),new Image()];MCAV[0].src="assets/img/craft/avatar.png";MCAV[1].src="assets/img/craft/avatar-wave.png";
function ground(g,W,H,top,under,base,R,hills){ // columns of blocks, 1-2 grass rows of variation
  const tops=[];
  for(let x=0,c=0;x<W;x+=16,c++){const h=hills&&R()<.18?4:3,y0=H-h*16;tops.push(y0);
    T(g,top,x,y0);T(g,under,x,y0+16);for(let y=y0+32;y<H;y+=16)T(g,base,x,y)}
  return tops;
}
function tree(g,x,y,R){const h=2+(R()*2|0),leaf=R()<.5?"leaves":"leaves_dark";for(let i=1;i<=h;i++)T(g,"log",x,y-16*i);
  for(const[dx,dy]of[[-16,-16*h-16],[0,-16*h-16],[16,-16*h-16],[0,-16*h-32],[-16,-16*h],[16,-16*h]])T(g,leaf,x+dx,y+dy)}
function walkers(list,dt,W){for(const a of list){a.x+=a.v*dt;if(a.x<-8||a.x>W-8){a.v=-a.v;a.x=Math.max(-8,Math.min(W-8,a.x))}if(Math.random()<dt*.15)a.v=-a.v}}
const CRAFT={
  /* quest log: plains, trees, sheep and pigs and a chicken, and Nathan walking past */
  plains:{h:112,px:2,build(W,H,R){
    const{c,g}=make(W,H),tops=ground(g,W,H,"grass_side","dirt","stone",R,true);
    for(let x=24,i=0;x<W-24;x+=56+R()*90|0,i++)if(R()<.7)tree(g,Math.round(x/16)*16,tops[Math.round(x/16)]||H-48,R);
    for(let x=0;x<W;x+=4)if(R()<.12){const t=tops[x/16|0];box(g,x,t-2,1,2,R()<.5?"#E8D23A":"#E04848");box(g,x,t-1,1,1,"#3C7A22")}
    const surf=x=>tops[Math.max(0,Math.min(tops.length-1,x/16|0))];
    const mobs=[["sheep",1],["pig",1],["sheep",1],["chicken",1],["pig",1]].map(([k])=>({k,x:R()*W,v:(R()<.5?-1:1)*(6+R()*8)}));
    return{bg:c,surf,mobs,clouds:Array.from({length:Math.max(2,W/180|0)},()=>({x:R()*W,y:4+R()*14,w:24+R()*36|0})),nate:{x:W*.3,v:14},wave:0};
  },frame(g,s,t,dt,W,H){
    for(const cl of s.clouds){cl.x+=dt*4;if(cl.x>W)cl.x=-cl.w;g.fillStyle="rgba(255,255,255,.85)";g.fillRect(cl.x|0,cl.y|0,cl.w,6);g.fillRect((cl.x+6)|0,(cl.y-4)|0,cl.w-12,4)}
    g.drawImage(s.bg,0,0);
    walkers(s.mobs,dt,W);
    for(const m of s.mobs){const sp=MC_S[m.k],y=s.surf(m.x+6)-sp.height+((Math.sin(t*8+m.x)>.6)?-1:0);put(g,sp,m.x,y,m.v<0)}
    const n=s.nate;if(s.wave>0)s.wave-=dt;else{n.x+=n.v*dt;if(n.x<4||n.x>W-20)n.v=-n.v;if(Math.random()<dt*.12)s.wave=1.8}
    const av=MCAV[s.wave>0&&Math.sin(t*9)>-.3?1:0];if(av.complete)g.drawImage(av,n.x|0,s.surf(n.x+8)-av.height+((s.wave<=0&&(t*6|0)%2)?-1:0));
  }},
  /* map: the Mojave at Edwards, a runway, cacti, a tumbleweed, and the RAAR drone docking overhead */
  mojave:{h:112,px:2,build(W,H,R){
    const{c,g}=make(W,H);ground(g,W,H,"sand","sand","terra_b",R,false);
    const rx=W*.42|0,rw=Math.min(W*.4,260)|0;for(let x=rx;x<rx+rw;x+=16){T(g,"asphalt",x,H-48);if(((x-rx)/16|0)%2===0)box(g,x+3,H-41,10,2,"#F2F2F2")}
    for(let x=20;x<W;x+=70+R()*80|0){if(x>rx-20&&x<rx+rw+10)continue;const h=1+(R()*3|0);for(let i=1;i<=h;i++)T(g,"cactus",x,H-48-16*i,14,16)}
    box(g,W-36,8,16,16,"#FFE68A");box(g,W-34,10,12,12,"#FFF3B8");
    return{bg:c,rx,rw,fl:null,next:1,weed:{x:-10,v:22}};
  },frame(g,s,t,dt,W,H){
    g.drawImage(s.bg,0,0);
    const w=s.weed;w.x+=w.v*dt;if(w.x>W+10)w.x=-30-Math.random()*200;put(g,MC_S.weed,w.x,H-53-Math.abs(Math.sin(t*5))*4,false);
    s.next-=dt;if(!s.fl&&s.next<=0)s.fl={p:0};
    if(s.fl){const f=s.fl;f.p+=dt/9;const x=W+20-(W+60)*f.p,y=16+Math.sin(f.p*6)*2,cl=Math.min(1,f.p/.5),e=1-Math.pow(1-cl,3);
      put(g,MC_S.mother,x,y,false);const dx=x+4+(20-16*e),dy=y+12-6*e;put(g,MC_S.drone,dx,dy,false);
      if(cl>=1&&(t*8|0)%2){box(g,dx+3,dy-2,2,2,"#FF55FF")}
      box(g,x+2,H-46,12,1,"rgba(0,0,0,.18)");if(f.p>=1){s.fl=null;s.next=5+Math.random()*5}}
  }},
  /* builds: a cross-section mine: ores, a lit tunnel with rails and a minecart, lava, and the rover up top */
  mine:{h:144,px:2,build(W,H,R){
    const{c,g}=make(W,H);
    for(let x=0;x<W;x+=16){T(g,"grass_side",x,32);T(g,"dirt",x,48);for(let y=64;y<H;y+=16)T(g,"stone",x,y)}
    const ORE=[["#55FFFF","#1E8F8A"],["#FFD83A","#B8860B"],["#E8352C","#7A0C10"],["#E08A5A","#8E4A26"],["#1B1B1B","#000"]];
    for(let x=0;x<W;x+=16)for(let y=64;y<H;y+=16)if(R()<.12){const[a,b]=ORE[R()*ORE.length|0];for(let k=0;k<5;k++){const ox=2+(R()*11|0),oy=2+(R()*11|0);box(g,x+ox,y+oy,2,2,a);box(g,x+ox+1,y+oy+1,1,1,b)}}
    const ty=112;box(g,0,ty-32,W,32,"rgba(0,0,0,.55)");                                   // tunnel
    for(let x=0;x<W;x+=6)box(g,x,ty-3,4,3,"#7A5233");box(g,0,ty-4,W,1,"#9A9A9A");          // ties and rail
    for(let x=40;x<W;x+=120){T(g,"planks",x,ty-32,4,32);T(g,"planks",x+28,ty-32,4,32);T(g,"planks",x,ty-34,32,4)}
    const lava=W-Math.min(120,W*.2)|0;for(let x=lava;x<W;x+=16)T(g,"amber_glow",x,H-16);
    const torches=[];for(let x=20;x<W;x+=120)torches.push(x);
    const shade=make(W,H);shade.g.fillStyle="rgba(4,4,10,.62)";shade.g.fillRect(0,48,W,H-48);shade.g.globalCompositeOperation="destination-out";
    for(const x of torches)glow(shade.g,x+1,ty-20,34,"rgba(0,0,0,.9)");glow(shade.g,lava+40,H-8,40,"rgba(0,0,0,.8)");
    g.drawImage(shade.c,0,0);for(const x of torches)put(g,MC_S.torch,x,ty-26,false);
    return{bg:c,ty,torches,lava,cart:{x:-20,v:26},rover:{x:W*.2,v:10}};
  },frame(g,s,t,dt,W,H){
    g.drawImage(s.bg,0,0);
    for(const x of s.torches)if(Math.sin(t*9+x)>.4)box(g,x+1,s.ty-27,1,1,"#FFF6C8");
    for(let x=s.lava;x<W;x+=8)if(Math.sin(t*3+x*.7)>.6)box(g,x+((t*5|0)%5),H-16,2,2,"#FFF080");
    const c=s.cart;c.x+=c.v*dt;if(c.x>W+20)c.x=-40;put(g,MC_S.cart,c.x,s.ty-8,false);box(g,c.x+4,s.ty-11,4,3,"#3C8F0C");
    const r=s.rover;r.x+=r.v*dt;if(r.x<0||r.x>W-18)r.v=-r.v;put(g,MC_S.rover,r.x,24-((t*6|0)%2),r.v<0);
  }},
  /* contact: a village at night: lit windows, torches, fireflies, a cat, and Nathan at the door */
  village:{h:112,px:2,build(W,H,R){
    const{c,g}=make(W,H),stars=[];for(let i=0;i<W/8;i++)stars.push({x:R()*W,y:R()*40,p:R()*6});
    box(g,W*.12|0,8,14,14,"#E8ECF2");box(g,(W*.12|0)+3,11,4,4,"#C9CED8");
    ground(g,W,H,"grass_side","dirt","stone",R,false);
    const wins=[];
    for(let x=30;x<W-60;x+=150+R()*80|0){const y=H-48;
      for(let i=0;i<4;i++){T(g,"cobble",x+16*i,y-16);T(g,i%3?"planks":"log",x+16*i,y-32);T(g,i%3?"planks":"log",x+16*i,y-48)}
      for(let k=0;k<3;k++)T(g,"planks",x-8+k*8,y-56-k*8,80-k*16,8);
      wins.push([x+18,y-42],[x+34,y-42]);box(g,x+50,y-32,10,16,"#3A2414")}
    return{bg:c,stars,wins,lights:[],flies:Array.from({length:12},()=>({x:R()*W,y:40+R()*40,p:R()*6})),cat:{x:W*.6,v:6},nate:W*.8};
  },frame(g,s,t,dt,W,H){
    for(const st of s.stars)if(Math.sin(t*1.5+st.p)>-.2)box(g,st.x,st.y,1,1,"rgba(255,255,255,.85)");
    g.drawImage(s.bg,0,0);
    for(const[x,y]of s.wins){const f=.75+.25*Math.sin(t*3+x);box(g,x,y,8,8,`rgba(255,${(180+40*f)|0},80,${f.toFixed(2)})`);glow(g,x+4,y+4,12,"rgba(255,190,90,.25)")}
    for(const f of s.flies){f.x+=Math.sin(t+f.p)*dt*8;f.y+=Math.cos(t*1.3+f.p)*dt*5;if(Math.sin(t*4+f.p)>0)box(g,f.x,f.y,1,1,"#DFFF5A")}
    const k=s.cat;k.x+=k.v*dt;if(k.x<10||k.x>W-20)k.v=-k.v;put(g,MC_S.cat,k.x,H-55,k.v<0);
    const av=MCAV[(t%5)<1.6&&Math.sin(t*9)>-.3?1:0];if(av.complete)g.drawImage(av,s.nate|0,H-48-av.height);
  }},
};

const PLAN={
  spider:{missions:"rooftops",tracker:"bridge",projects:"subway",contact:"night"},
  cyber:{missions:"mega",tracker:"badlands",projects:"under",contact:"roof"},
  hail:{missions:"voyage",tracker:"petrova",projects:"tunnel",contact:"adrian"},
  craft:{missions:"plains",tracker:"mojave",projects:"mine",contact:"village"},
};

/* ---------- perched critters on titles ---------- */
const PERCH={
  spider:{missions:"pigeon",projects:"spider",contact:"hero"},
  cyber:{missions:"drone",tracker:"drone",projects:"cat",contact:"catY"},
  hail:{missions:"rocky",tracker:"beetle",projects:"astro",contact:"rocky"},
  craft:{missions:"chicken",tracker:"pig",projects:"sheep",contact:"nathan"},
};
const PSIZE={spider:[11,16],rocky:[20,17],astro:[12,16],chicken:[10,10],pig:[16,8],sheep:[17,9],nathan:[16,36]};
function perchFrame(kind,g,t,w,h){
  g.clearRect(0,0,w,h);
  if(kind==="pigeon")put(g,S.pigeon[(Math.sin(t*3)>.5)?1:0],5,h-4,true);
  else if(kind==="spider"){const y=5+Math.round((Math.sin(t*1.3)*.5+.5)*(h-10)),x=w-4;
    g.fillStyle="rgba(200,200,210,.9)";g.fillRect(0,0,3,1);g.fillRect(0,1,2,1);g.fillRect(0,2,1,1); // tuft on the title's corner
    line(g,1,1,x,y,"rgba(160,160,170,.9)");put(g,S.spider,x-3,y,false)}
  else if(kind==="hero")put(g,S.crouch,3,h-8,false);
  else if(kind==="drone"){const y=2+Math.round(Math.sin(t*2)*1.5+1.5);put(g,S.drone,4,y,false);if((t%1)<.5)box(g,7,y+3,1,1,"#FF2A3D");g.fillStyle=`rgba(0,240,255,${(.15+.1*Math.sin(t*6)).toFixed(2)})`;g.beginPath();g.moveTo(7,y+4);g.lineTo(1,h);g.lineTo(13,h);g.fill()}
  else if(kind==="rocky"){const tap=(t%5)>3.6;eridian(g,4,h-11,t,false,tap?4:-1);if(tap&&((t*3)%1)<.5)put(g,H_S.note,13,1+((t*6|0)%2),false)}
  else if(kind==="beetle"){const y=4+Math.round(Math.sin(t*2)*1.5);put(g,H_S.beetle,6,y,false);exhaust(g,5,y+1,4,t,1)}
  else if(kind==="astro"){const y=3+Math.round(Math.sin(t*1.4)*2);put(g,H_S.astro[(t*1.2|0)%2],3,y,false)}
  else if(kind==="chicken"||kind==="pig"||kind==="sheep"){const sp=MC_S[kind];put(g,sp,1+((t*1.5|0)%2),h-sp.height-((Math.sin(t*5)>.7)?1:0),true)}
  else if(kind==="nathan"){const av=MCAV[(t%4)<1.4&&Math.sin(t*9)>-.3?1:0];if(av.complete)g.drawImage(av,0,h-av.height)}
  else if(kind==="cat"||kind==="catY"){const sp=S[kind];put(g,sp[(t%4)<3.8?0:1],3,h-7,false);box(g,11,h-2-((Math.sin(t*2.4)>0)?1:0),2,1,"#05060B")}
}

/* ---------- wiring ---------- */
const strips=[],perches=[];let raf=0,last=0;
function setup(){
  for(const s of strips)s.el.remove();for(const p of perches)p.el.remove();strips.length=0;perches.length=0;
  document.querySelectorAll(".pw-on").forEach(e=>e.classList.remove("pw-on"));
  if(window.ncFilmSkin&&ncFilmSkin())return; // photo-led universe, no pixel strips
  const k=PLAN[skin()]?skin():"spider";
  if(k==="craft"&&!atlas(setup))return; // build once the texture atlas has loaded
  for(const[id,name]of Object.entries(PLAN[k])){
    const sec=document.getElementById(id);if(!sec)continue;
    const sc=({cyber:CYBER,hail:HAIL,craft:CRAFT}[k]||SPIDER)[name],el=document.createElement("canvas");
    el.className="pw-strip";el.setAttribute("aria-hidden","true");el.style.height=sc.h*(sc.px||PX)+"px";sec.classList.add("pw-on");sec.appendChild(el);
    strips.push({el,sec,sc,seed:id.length*97+name.length*13,s:null,vis:false,W:0});
  }
  for(const[id,kind]of Object.entries(PERCH[k])){
    const sec=document.getElementById(id);if(!sec)continue;
    const host=id==="contact"?sec.querySelector(".bubble"):sec.querySelector(".section-title");if(!host)continue;
    const[w,h]=PSIZE[kind]||[16,12],el=document.createElement("canvas");
    el.width=w;el.height=h;el.className="pw-perch pw-"+kind;el.setAttribute("aria-hidden","true");el.style.width=w*PERCH_PX+"px";el.style.height=h*PERCH_PX+"px";
    host.classList.add("pw-host");host.appendChild(el);perches.push({el,g:el.getContext("2d"),kind,w,h,vis:false});
  }
  size();for(const x of[...strips,...perches])io.observe(x.el);kick();
}
// skies are transparent so the section colour shows through: clear before every frame
function draw(st,t,dt){st.g.clearRect(0,0,st.W,st.sc.h);st.sc.frame(st.g,st.s,t,dt,st.W,st.sc.h)}
function size(){
  for(const st of strips){const W=Math.max(40,Math.ceil(st.el.clientWidth/(st.sc.px||PX))),H=st.sc.h;
    if(W===st.W&&st.s)continue;st.W=W;st.el.width=W;st.el.height=H;st.g=st.el.getContext("2d");st.g.imageSmoothingEnabled=false;
    st.s=st.sc.build(W,H,rng(st.seed));draw(st,3,0)}
  for(const p of perches)perchFrame(p.kind,p.g,3,p.w,p.h);
}
const io=new IntersectionObserver(es=>{for(const e of es){const x=strips.find(s=>s.el===e.target)||perches.find(p=>p.el===e.target);if(x)x.vis=e.isIntersecting}kick()},{rootMargin:"80px"});
function loop(now){
  raf=0;const dt=Math.min(.1,(now-last)/1000||0);
  if(now-last>=(window.ncPerf?ncPerf.minDt("strip"):33)){last=now;const t=now/1000;
    for(const st of strips)if(st.vis&&st.s)draw(st,t,dt);
    for(const p of perches)if(p.vis)perchFrame(p.kind,p.g,t,p.w,p.h);}
  if(!still()&&!document.hidden&&(strips.some(s=>s.vis)||perches.some(p=>p.vis)))raf=requestAnimationFrame(loop);
}
function kick(){if(!raf&&!still()){last=performance.now();raf=requestAnimationFrame(loop)}}
let rt=0;addEventListener("resize",()=>{clearTimeout(rt);rt=setTimeout(size,200)});
document.addEventListener("skinchange",()=>setTimeout(setup,60));
document.addEventListener("litechange",kick);
document.addEventListener("visibilitychange",kick);
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",setup);else setup();
})();
