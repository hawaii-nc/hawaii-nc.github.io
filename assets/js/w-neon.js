/* Neon Honolulu: the islands a century on. The film runs from a wet rooftop landing platform, over the edge and down between the towers,
   and out over the harbour. The page below is laid out like a harbour schedule: work as berths across the terms, projects as a drone bay,
   contact at dawn. The open Summer 2027 berth starts Channel Run (w-neon-game.js). Rendered with tools/neon. */
(function(){
"use strict";
const IMG="assets/img/neon/",{sm,clamp}=ncWorld.tools,pic=(n,alt)=>`<picture><source media="(max-aspect-ratio:4/5)" srcset="${IMG}${n}-p.webp"><img src="${IMG}${n}.webp" alt="${alt}" loading="lazy" decoding="async"></picture>`;

/* ---------- work: newest first in reading order, each berth under its own term ---------- */
const berth=(j,i,n)=>{
  const body=`${j.logo?`<img class="lg" src="${j.logo}" alt="" loading="lazy" decoding="async">`:""}<b>${j.open?j.role:j.name}</b>${j.open?"":`<span class="ro">${j.role}</span>`}<span class="li">${j.line}</span>`;
  return`<li class="${j.open?"open":""}" style="--col:${n-i};--i:${i}"><span class="term">${j.when==="Next"?j.name:j.when}</span><div class="ne-berth rise">${body}${
    j.open?`<button class="wd-btn on" type="button" data-channel aria-haspopup="dialog">Unseal the manifest</button>`:
    j.id?`<button class="more" type="button" data-open="${j.id}" aria-label="Open the project from ${j.name}">Read the project</button>`:""}</div></li>`};

const top=d=>`<section class="ne-intro"><div class="wrap"><div><p class="big">${d.lede}</p><ul>${d.facts.map(f=>`<li>${f}</li>`).join("")}</ul></div>
  <figure><img src="${d.photo}" alt="${d.photoAlt}" loading="lazy" decoding="async"><figcaption>${d.photoCap}</figcaption></figure></div></section>
<section class="ne-work" id="w-work"><div class="ne-scene watch">${pic("market","A night market on the harbour quay in the rain, with lit stalls under awnings")}<div class="wrap"><h2>Work</h2></div></div>
  <div class="wrap"><ol class="ne-berths" style="--n:${d.jobs.length}">${d.jobs.map((j,i)=>berth(j,i,d.jobs.length)).join("")}</ol></div></section>
<section class="ne-proj" id="w-projects"><div class="ne-scene watch">${pic("bay","A drone maintenance bay at night, open to the harbour")}<div class="wrap"><h2>Projects</h2></div></div>
  <div class="wrap ne-bay"><nav class="ne-index" aria-label="Projects on this page"><ul>${d.projects.map(p=>`<li><a href="#ne-${p.id}">${p.title}</a></li>`).join("")}</ul></nav>
  <div class="ne-list">${d.projects.map(p=>`<article id="ne-${p.id}"><button class="ph" type="button" data-open="${p.id}" tabindex="-1" aria-hidden="true"><img src="${p.img}" alt="" loading="lazy" decoding="async"></button>
    <div class="tx"><h3>${p.title}</h3><div><p class="org">${p.org}</p><p>${p.text}</p>${p.tags.length?`<ul class="tags" aria-label="Tools and topics">${p.tags.map(t=>`<li>${t}</li>`).join("")}</ul>`:""}<button class="wd-btn" type="button" data-open="${p.id}" aria-label="Read the full project: ${p.title}">Read the full project</button></div></div></article>`).join("")}</div></div></section>`;

const tail=d=>`<section class="ne-contact" id="w-contact"><div class="ne-dawn watch">${pic("dawn","Dawn over the harbour, with Diamond Head behind the towers")}</div>
  <div class="wrap"><h2>Let’s build something.</h2><p>I’m looking for a Summer 2027 robotics or autonomy internship. LinkedIn is the fastest way to reach me.</p>
  <div class="wd-act"><a class="wd-btn on" href="${d.linkedin}" target="_blank" rel="noopener">LinkedIn</a><a class="wd-btn" href="${d.github}" target="_blank" rel="noopener">GitHub</a><a class="wd-btn" href="${d.resume}">Resume</a></div></div></section>`;

const hero=()=>`<h1><span>Nathan</span> <span>Chong</span></h1><div class="wd-lead"><div class="wrap"><p>Robots, drones, and the embedded software that keeps them from crashing.</p>
  <div class="wd-act"><a class="wd-btn on" href="#projects">See my projects</a><a class="wd-btn" href="resume (3).pdf">Resume</a></div></div></div>`;

/* ---------- live rain over the film: three depths of streaks, and rings where drops land on the platform ---------- */
const DROPS=Array.from({length:150},(_,i)=>({x:Math.random(),y:Math.random(),z:i%3,v:.85+Math.random()*.4,a:.5+Math.random()*.5}));
const RINGS=Array.from({length:26},()=>({x:Math.random(),y:Math.random(),t:Math.random()}));
function overlay(g,W,H,s){
  const n=s.lite?45:DROPS.length,at=clamp(s.at),lean=.045+.05*sm(.2,.6,at)*(1-sm(.75,1,at))+s.mx*.012,tint=["150,196,200","176,214,214","214,232,230"];
  g.lineCap="round";
  for(let z=0;z<3;z++){ // far, middle, near
    const len=H*[.028,.05,.095][z],sp=[.9,1.35,2.1][z],w=Math.max(.6,W/1920*[.8,1.15,1.7][z]);g.lineWidth=w;g.strokeStyle=`rgba(${tint[z]},${[.13,.15,.1][z]})`;g.beginPath();
    for(let i=0;i<n;i++){const d=DROPS[i];if(d.z!==z)continue;const y=(d.y+s.t*sp*d.v)%1.15-.1,x=((d.x-lean*y*2+s.t*.01)%1+1)%1;g.moveTo(x*W,y*H);g.lineTo(x*W-lean*len,y*H+len*d.a)}
    g.stroke();
  }
  const deck=1-sm(.06,.2,at);if(deck>.02&&!s.lite){g.lineWidth=Math.max(.7,W/1920);
    for(const r of RINGS){r.t+=s.dt*1.9;if(r.t>1){r.t=0;r.x=Math.random();r.y=Math.random()}
      const y=.72+r.y*.28,k=(y-.6)*2.6,R=W*.011*k*r.t;g.strokeStyle=`rgba(190,222,220,${(.26*(1-r.t)*deck).toFixed(3)})`;g.beginPath();g.ellipse(r.x*W,y*H,R,R*.34,0,0,6.283);g.stroke()}}
}

/* ---------- the game file loads the first time it is asked for ---------- */
let loading=null;
const game=()=>loading||(loading=new Promise((ok,no)=>{if(window.ncChannelRun){ok();return}const s=document.createElement("script");s.src="assets/js/w-neon-game.js";s.onload=ok;s.onerror=()=>{loading=null;s.remove();no()};document.head.append(s)}));
const onClick=e=>{const b=e.target.closest("[data-channel]");if(b)game().then(()=>ncChannelRun(b,document.querySelector(".ne-contact a.on").href)).catch(()=>{location.hash="#contact"})};

/* the index beside the projects follows the page */
let spy=null;
function enter(){
  document.addEventListener("click",onClick);
  const links=new Map([...document.querySelectorAll(".ne-index a")].map(a=>[a.hash.slice(1),a]));
  const above=new Set(),order=[...links.keys()];
  // a project counts as reached once its top passes 40% of the screen, so a jump from anywhere on the page still marks the right one
  spy=new IntersectionObserver(es=>{es.forEach(e=>e.isIntersecting?above.add(e.target.id):above.delete(e.target.id));const now=order.filter(i=>above.has(i)).pop()||order[0];links.forEach((a,id)=>id===now?a.setAttribute("aria-current","true"):a.removeAttribute("aria-current"))},{rootMargin:"200000px 0px -60% 0px"});
  document.querySelectorAll(".ne-list article").forEach(a=>spy.observe(a));
}
function leave(){document.removeEventListener("click",onClick);if(spy)spy.disconnect()}

const world={id:"neon",film:{frames:81,wide:[1920,1080],tall:[900,1600]},still:0,vh:480,end:.82,drift:0,labels:{foot:"Honolulu, a century on."},hero,top,tail,overlay,enter,leave};
ncWorld(world);
/* While the page moves, neighbouring frames are mixed so the take stays smooth. When it stops, the film settles on the nearest
   whole frame, so what is left on screen is one sharp picture and not a double exposure. */
const draw=world.player.draw,LAST=80;let pos=-1,was=0,then=0;
world.player.draw=(g,W,H,at,zoom,ox)=>{
  const now=performance.now(),dt=Math.min(.1,(now-then)/1000)||.016,x=Math.max(0,Math.min(1,at))*LAST,speed=Math.abs(x-was)/dt;then=now;was=x;
  const to=speed>1.2?x:Math.round(x);pos=pos<0||Math.abs(to-pos)>6?to:pos+(to-pos)*(1-Math.exp(-dt/.08));if(speed<=1.2&&Math.abs(to-pos)<.012)pos=to;
  return draw(g,W,H,pos/LAST,zoom,ox);
};
})();
