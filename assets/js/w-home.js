/* Homestead: a small block-built house before dawn, and the valley outside its door. The page after the film is the field journal
   kept in that house. Film, pictures and the map line art are made by tools/home/. */
(function(){
"use strict";
const I="assets/img/home/",T=ncWorld.tools,phone=()=>innerWidth<=760;
/* where the fire and the two lamps sit in the picture, every 4th frame: [x, y, size] as parts of the frame. Written by tools/home/spots.py */
const SPOT={"d":{"fire":[[0.403,0.724,0.225],[0.393,0.724,0.233],[0.381,0.724,0.241],[0.348,0.723,0.258],[0.264,0.718,0.293],[0.134,0.721,0.346],[0.009,0.748,0.405],[-0.103,0.789,0.467],[-0.185,0.828,0.522],[-0.152,0.867,0.539],[-0.103,0.912,0.552],[-0.101,0.953,0.581]],"bench":[[0.893,0.614,0.31],[0.902,0.611,0.323],[0.911,0.607,0.34],[0.914,0.598,0.367],[0.893,0.572,0.412],[0.856,0.538,0.473],[0.843,0.528,0.547],[0.855,0.534,0.636],[0.895,0.548,0.737],[1.031,0.613,0.878],[1.232,0.716,1.092],[1.487,0.837,1.413]],"mantel":[[0.302,0.487,0.2],[0.289,0.479,0.207],[0.271,0.469,0.216],[0.227,0.45,0.233],[0.118,0.408,0.27],[-0.062,0.352,0.331],[-0.248,0.312,0.402],[-0.428,0.283,0.477],[-0.574,0.26,0.545],[-0.536,0.283,0.554],[-0.471,0.318,0.554],[-0.486,0.329,0.583]]},"p":{"fire":[[0.312,0.662,0.13],[0.297,0.661,0.133],[0.277,0.66,0.137],[0.218,0.657,0.144],[0.063,0.651,0.159],[-0.176,0.646,0.183],[-0.405,0.647,0.211],[-0.605,0.653,0.238],[-0.741,0.664,0.263],[-0.587,0.676,0.259],[-0.432,0.697,0.256],[-0.393,0.725,0.267]],"bench":[[1.196,0.597,0.176],[1.208,0.595,0.183],[1.22,0.592,0.19],[1.207,0.585,0.201],[1.123,0.569,0.217],[1.0,0.545,0.236],[0.921,0.525,0.259],[0.877,0.51,0.284],[0.896,0.507,0.315],[1.122,0.541,0.374],[1.456,0.596,0.473],[1.867,0.665,0.628]],"mantel":[[0.132,0.525,0.114],[0.111,0.521,0.118],[0.083,0.516,0.122],[0.009,0.505,0.129],[-0.185,0.483,0.146],[-0.507,0.451,0.176],[-0.859,0.421,0.214],[-1.213,0.393,0.256],[-1.503,0.374,0.296],[-1.246,0.394,0.278],[-0.994,0.422,0.261],[-0.951,0.438,0.268]]}};
const pic=(n,alt,cls="")=>`<picture><source media="(max-aspect-ratio:4/5)" srcset="${I}${n}-p.webp"><img class="${cls}" src="${I}${n}.webp" alt="${alt}" loading="lazy" decoding="async"></picture>`;
const more=(id,title)=>`<button class="wh-more" type="button" data-open="${id}" aria-label="Open the project: ${title}">Read the full project</button>`;

function top(d){
  const J=phone()?d.jobs:[...d.jobs].reverse(),at=[[124,413,20],[186,422,322],[481,500,622],[1008,468,922]],n=d.jobs.length;
  const job=j=>{const k=n-1-d.jobs.indexOf(j);return`<li class="wh-job k${k}${j.open?" open":""}"><p class="when">${j.when}</p><h3>${j.name}</h3><p class="role">${j.role}</p><p>${j.line}</p>${j.id?more(j.id,j.name):j.open?`<a class="wh-more" href="#contact">Contact</a>`:""}${j.logo?`<img src="${j.logo}" alt="" loading="lazy" decoding="async">`:""}</li>`};
  const sheet=(p,i)=>`<article class="wh-sheet s${i} rise"><img src="${p.img}" alt="" loading="lazy" decoding="async"><div class="tx"><header><h3>${p.title}</h3><p class="org">${p.org}</p><p class="role">${p.role}<br>${p.dates}</p></header><div><p>${p.text}</p><p class="tags">${p.tags.join(", ")}</p>${more(p.id,p.title)}</div></div></article>`;
  return `<div class="wh-paper">
<section class="wh-intro"><div class="wrap"><div class="rise"><p class="big">${d.lede}</p><ul>${d.facts.map(f=>`<li>${f}</li>`).join("")}</ul></div>
<figure class="rise"><span class="mount"><img src="${d.photo}" alt="${d.photoAlt}" width="760" height="955" loading="lazy" decoding="async"></span><figcaption>${d.photoCap}</figcaption></figure></div></section>
<section class="wh-work" id="w-work"><div class="wrap"><h2 class="wd-h rise">Work</h2>
<div class="wh-map watch" aria-hidden="true"><div class="in"><img src="${I}valley.svg" alt="" decoding="async"><svg viewBox="0 158 1200 562"><defs><mask id="whm" maskUnits="userSpaceOnUse" x="0" y="100" width="1200" height="640"><path class="draw" pathLength="1" d="${TRAIL}"/></mask></defs>
<path class="trail" mask="url(#whm)" d="${TRAIL}"/>${at.map(([x,y,c],k)=>`<g class="stop k${k}"><path class="lead" d="M${x} ${y+13}C${x} ${y+90} ${c} ${600-(k==1?18:0)} ${c} 716"/><circle cx="${x}" cy="${y}" r="9"/><circle class="dot" cx="${x}" cy="${y}" r="3.6"/></g>`).join("")}</svg></div></div>
<ol class="wh-jobs">${J.map(job).join("")}</ol></div></section></div>
<section class="wh-proj" id="w-projects"><div class="wh-bench watch">${pic("bench","")}<div class="wrap"><h2 class="wd-h">Projects</h2></div></div>
<div class="wrap wh-sheets">${d.projects.map(sheet).join("")}</div></section>
<div class="wh-camp watch">${pic("camp","")}</div>`;
}
const TRAIL="M134,414L140,415L163,421L192,422L207,423L220,429L261,451L275,458L289,463L335,470L396,476L415,480L447,492L466,495L489,495L541,491L688,488L838,477L985,468";
const tail=d=>`<section class="wh-end" id="w-contact"><div class="bg watch">${pic("night","")}</div><div class="wrap"><h2 class="wd-h rise">Let’s build something.</h2><p class="rise">I’m looking for a Summer 2027 robotics or autonomy internship. LinkedIn is the fastest way to reach me.</p><div class="wd-act rise"><a class="wd-btn on" href="${d.linkedin}" target="_blank" rel="noopener">LinkedIn</a><a class="wd-btn" href="${d.github}" target="_blank" rel="noopener">GitHub</a><a class="wd-btn" href="${d.resume}">Resume</a></div></div></section>`;

/* live light over the film: the fire breathes, dust hangs in the room, and a few birds cross the valley at the end */
const R=(i,k)=>{const v=Math.sin(i*127.1+k*311.7)*43758.5453;return v-Math.floor(v)};
const wob=(t,k)=>.5+.22*Math.sin(t*7.3+k)+.16*Math.sin(t*12.7+k*2.1)+.12*Math.sin(t*21.1+k*3.7);
/* the film has extra real frames where the camera steps out of the door and off the porch, so that it never jumps; AT gives each file its place in the move, counted 0..80 */
const AT=[...Array(81).keys(),52.5,53.5,54.333,54.667,55.333,55.667,56.333,56.667,57.5,58.5,59.5,60.333,60.667,61.333,61.667,62.5,63.5].sort((a,b)=>a-b),LAST=AT.length-1;
const shot=p=>{const x=T.clamp(p)*LAST,i=Math.floor(x);return AT[i]+((AT[i+1]??AT[i])-AT[i])*(x-i)};
/* neighbouring frames are mixed while the page moves; when it stops, the picture settles on one whole frame */
function settle(player){
  const draw=player.draw;let was=0,then=0,rest=0;
  player.draw=(g,W,H,p,z,ox)=>{
    const x=T.clamp(p)*LAST,now=performance.now(),dt=Math.min(.1,Math.max(.001,(now-then)/1000)),i=Math.floor(x);
    rest+=((x>6&&Math.abs(x-was)/dt<.8?1:0)-rest)*(1-Math.exp(-dt*6));was=x;then=now;
    const e=.36-.34*rest;return draw(g,W,H,(i+(x>6?T.sm(.5-e,.5+e,x-i):x-i))/LAST,z,ox);
  };
}
function overlay(g,W,H,s){
  const tall=innerWidth/innerHeight<.8,m=tall?[900,1600]:[1920,1080],k=Math.max(W/m[0],H/m[1])*1.03,w=m[0]*k,h=m[1]*k,x0=(W-w)/2+s.mx*.5*(w-W)/2,y0=(H-h)/2,f=shot(s.at),S=SPOT[tall?"p":"d"];
  g.save();g.globalCompositeOperation="screen";
  for(const n in S){
    const a=S[n],i=Math.min(a.length-1,f/4),q=a[Math.floor(i)],r=a[Math.ceil(i)];if(!q||!r||f>4*(a.length-1))continue;
    const e=i%1,x=x0+w*(q[0]+(r[0]-q[0])*e),y=y0+h*(q[1]+(r[1]-q[1])*e),z=h*(q[2]+(r[2]-q[2])*e)*(n==="fire"?1:.42);
    if(x<-z||x>W+z||y<-z||y>H+z)continue;
    const al=(n==="fire"?.30:.16)*wob(s.t*(n==="fire"?1:.6),n.length)*T.clamp((a.length-1-i)*1.2),G=g.createRadialGradient(x,y,0,x,y,z);
    G.addColorStop(0,`rgba(255,150,60,${al})`);G.addColorStop(.35,`rgba(255,110,30,${al*.45})`);G.addColorStop(1,"rgba(255,90,20,0)");g.fillStyle=G;g.fillRect(x-z,y-z,2*z,2*z);
  }
  if(!s.lite&&f<58){
    const fade=T.clamp((58-f)/12),near=1+f/50;
    for(let i=0;i<44;i++){
      const u=(R(i,1)+s.t*.004*(R(i,2)-.5)+.012*Math.sin(s.t*.23+i))%1,v=((R(i,3)-s.t*.0035*(.4+R(i,4)))%1+1)%1,z=(.5+1.5*R(i,5)**2)*H/900*near,al=fade*(.10+.34*R(i,6))*(.5+.5*Math.sin(s.t*(.4+R(i,7))+i*2));
      g.fillStyle=`rgba(255,196,128,${Math.max(0,al)})`;g.beginPath();g.arc(u*W,v*H,z,0,7);g.fill();
    }
  }
  g.restore();
  const b=T.sm(70,80,f);
  if(b>0&&!s.lite){
    g.save();
    for(let i=0;i<8;i++){      // five in a loose line, three further off
      const far=i>4,n=far?i-5:i,c=(s.t*.010+(far?.52:.16))%1.2,side=n%2?1:-1,row=Math.ceil(n/2),z=h*(far?.0021:.0030)*(1+.35*R(i,11)),
        x=x0+w*(tall?.02+.96*c:.20+.66*c)-h*(.024*row+.012*R(i,9))*(far?.7:1),y=y0+h*((tall?.285:.175)-.045*c+(far?.035:0)+side*.0105*row+.007*(R(i,10)-.5)+.004*Math.sin(s.t*.6+i*1.3)),
        fl=.28+.72*Math.sin(s.t*(5.5+1.5*R(i,12))+i*1.7)*T.clamp(.15+Math.sin(s.t*.42+i*1.1)),up=y-z*(.30+.55*fl),tip=y-z*.8*fl;
      g.fillStyle=`rgba(58,42,34,${b*(far?.42:.6)*T.clamp(c*7)*T.clamp((1.12-c)*7)})`;g.beginPath();g.moveTo(x-z*1.6,tip);g.quadraticCurveTo(x-z*.6,up,x,y);g.quadraticCurveTo(x+z*.6,up,x+z*1.6,tip);g.quadraticCurveTo(x+z*.6,up+z*.36,x,y+z*.36);g.quadraticCurveTo(x-z*.6,up+z*.36,x-z*1.6,tip);g.fill();
    }
    g.restore();
  }
}
const hero=document.getElementById("wdHero"),root=document.documentElement;
const world={id:"home",film:{frames:AT.length,wide:[1920,1080],tall:[900,1600],blend:true,blendMax:1},still:0,vh:560,end:.84,drift:.03,top,tail,overlay,
  paint(){root.classList.toggle("wh-past",scrollY>hero.offsetHeight-(T.REDUCE?0:innerHeight*.3)-90)}, // the paper slides over the last of the film, so the header turns solid a little earlier than the engine does it
  leave(){root.classList.remove("wh-past")}};
ncWorld(world);settle(world.player);
})();
