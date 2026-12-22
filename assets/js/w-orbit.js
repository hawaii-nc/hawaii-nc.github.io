/* First Light: a survey ship reaches a double sun. The film is one rendered camera move (tools/orbit): out of the giant's shadow, down through
   its rings, and on to an ocean moon where the scout docks. The page after it is laid out like a mission log.
   All words about Nathan come from index.html through worlds.js; the height line reads the same curve that drove the camera. */
(function(){
"use strict";
const D="assets/img/orbit/",{sm,clamp,REDUCE}=ncWorld.tools,q=(s,e=document)=>e.querySelector(s);
/* camera height above the ring plane, asinh(metres/15), from tools/orbit/path.py */
const HT=[[0,9],[.12,9.6],[.24,11.4],[.34,12],[.42,11],[.48,8.4],[.53,4.8],[.56,2.2],[.59,0],[.62,-2.2],[.655,-4.8],[.7,-8.8],[.76,-11.5]];
/* the film spends extra frames on the crossing (SUB in path.py), so position in the frames is turned back into the camera's own time */
const SUB={34:2,35:3,36:2,41:2,42:3,43:4,44:5,45:5,46:5,47:5,48:5,49:4,50:3,51:3,52:3,53:4,54:4,55:4,56:4,57:2,58:2,59:2,60:2,61:2,64:2,65:2,66:2,67:2,68:2,69:2,70:2,71:2,72:2,73:2,74:2,75:2,76:2,77:2},FR=(()=>{let n=1;for(let i=0;i<80;i++)n+=SUB[i]||1;return n})();
const when=at=>{let k=clamp(at)*(FR-1);for(let i=0;i<80;i++){const m=SUB[i]||1;if(k<=m)return(i+k/m)/80;k-=m}return 1};
const height=s=>{let i=0;while(i<HT.length-2&&s>HT[i+1][0])i++;const a=HT[i],b=HT[i+1];return 15*Math.sinh(a[1]+(b[1]-a[1])*clamp((s-a[0])/(b[0]-a[0])))};
const say=m=>{const v=Math.abs(m),n=v>=1e4?Math.round(v/1e3).toLocaleString("en-US")+" km":v>=1e3?(v/1e3).toFixed(1)+" km":Math.round(v/(v>100?10:1))*(v>100?10:1)+" m";return v<4?"Crossing the ring plane":`${n} ${m>0?"above":"below"} the ring plane`};

const row=j=>{const T=j.id?"button":j.open?"a":"div",at=j.id?`type="button" data-open="${j.id}"`:j.open?'href="#contact"':"";
  return`<${T} class="ob-row rise" ${at}><span class="when">${j.when}</span><span class="who"><b>${j.name}</b>${j.role}</span><span class="line">${j.line}${j.id?'<span class="go">Read the project</span>':j.open?'<span class="go">Get in touch</span>':""}</span>${j.logo?`<img src="${j.logo}" alt="" loading="lazy" decoding="async">`:"<i></i>"}</${T}>`};
const words=p=>`<h3>${p.title}</h3><p class="org">${p.org}<br>${p.role}, <span>${p.dates}</span></p>`,
  rest=p=>`<p>${p.text}</p><p class="tags">${p.tags.join(", ")}</p><button class="wd-btn" type="button" data-open="${p.id}" aria-label="Open the project: ${p.title}">Read the full project</button>`;
const POS={rma:["16/10"],petal:["4/3"],urc:["4/5","50% 60%"],kokua:["16/10","32% 50%"]};
const plate=(p,c="")=>{const o=POS[p.id]||["3/2"];return`<article class="ob-plate ${c}"><button class="ph rise" type="button" data-open="${p.id}" tabindex="-1" aria-hidden="true" style="--ar:${o[0]}"><img src="${p.img}" alt="" loading="lazy" decoding="async" style="object-position:${o[1]||"50% 50%"}"></button><div class="rise">${words(p)}${rest(p)}</div></article>`};

let alt=null,dock=null,said="";
/* slow dust near the lens, and ice that catches a sun for a moment while the ring goes by */
const N=30,R=Array.from({length:N},(_,i)=>{const r=n=>{const v=Math.sin(i*91.7+n*47.3)*43758.5453;return v-Math.floor(v)};return{x:r(1),y:r(2),z:.3+r(3)*1.2,a:r(4)*6.283,s:.5+r(5)}});
function overlay(g,W,H,s){
  if(s.lite)return;const p=when(s.at),ring=sm(.44,.56,p)*(1-sm(.62,.7,p)),calm=sm(.16,.3,p)*.45;if(ring+calm<.01)return;
  g.globalCompositeOperation="lighter";
  for(const f of R){
    const x=(f.x+s.t*.0035*f.z+s.mx*.006*f.z)%1,y=(f.y+s.t*.0016*f.s-p*f.z*.5+2)%1,k=Math.pow(.5+.5*Math.sin(s.t*f.s*.9+f.a+p*60*f.s),14),r=H*(.0009+.0007*f.z),o=(.10+k*.75)*(ring*.8+calm*.35);
    if(o<.02)continue;const X=((x+1)%1)*W,Y=y*H,q=g.createRadialGradient(X,Y,0,X,Y,r*4);q.addColorStop(0,`rgba(255,240,218,${o})`);q.addColorStop(.3,`rgba(255,226,190,${o*.35})`);q.addColorStop(1,"rgba(255,220,180,0)");g.fillStyle=q;g.fillRect(X-r*4,Y-r*4,r*8,r*8);
  }
  g.globalCompositeOperation="source-over";
}

const world={
  id:"orbit",film:{frames:FR},vh:720,end:.86,drift:.045,still:17,labels:{work:"Work",projects:"Projects",map:"Map",where:"Where I’ve been"},
  hero(d){
    const j=d.jobs.find(x=>x.id==="raar")||{},say=q(".cv-lead p");
    return`<h1><span>${d.name[0]}</span> <span>${d.name[1]}</span></h1>
    <div class="wd-lead"><div class="ob-w"><p>${say?say.textContent:""}</p><div class="wd-act"><a class="wd-btn on" href="#projects">See my projects</a><a class="wd-btn" href="${d.resume}">Resume</a></div></div></div>
    <p class="ob-alt" aria-hidden="true"></p>
    <div class="ob-dock"><p>${j.line||""}</p><button class="ob-link" type="button" data-open="raar">${j.name}, ${j.when}</button></div>`},
  top(d){
    const P=Object.fromEntries(d.projects.map(p=>[p.id,p])),r=P.raar,a=P.anteres;
    return`<section class="ob-open"><div class="ob-w">
      <figure class="rise"><img src="${d.photo}" width="760" height="955" alt="${d.photoAlt}" loading="lazy" decoding="async"><figcaption>${d.photoCap}</figcaption></figure>
      <div class="txt"><p class="big rise">${d.lede}</p><ul class="rise">${d.facts.map(f=>`<li>${f}</li>`).join("")}</ul></div></div></section>
    <section class="ob-work" id="w-work"><div class="ob-view watch"><picture><source media="(max-aspect-ratio:4/5)" srcset="${D}window-p.webp"><img src="${D}window.webp" alt="Late amber light through the scout’s window: the pale giant and its rings outside, an open notebook and pencil on the sill" loading="lazy" decoding="async"></picture><h2 class="wd-h ob-w rise">Work</h2></div>
      <div class="ob-w ob-rows">${d.jobs.map(row).join("")}</div></section>
    <section class="ob-proj" id="w-projects"><div class="ob-view dock watch"><picture><source media="(max-aspect-ratio:4/5)" srcset="${D}dock-p.webp"><img src="${D}dock.webp" alt="The scout’s docking ring a hand’s width from the carrier’s magnetic capture ring" loading="lazy" decoding="async"></picture><h2 class="wd-h ob-w rise">Projects</h2></div>
      <div class="ob-w"><article class="ob-lead"><div class="rise">${words(r)}</div><div class="rise">${rest(r)}</div>
        <button class="ph rise" type="button" data-open="raar" tabindex="-1" aria-hidden="true" style="--ar:1200/362"><img src="${r.img}" alt="" loading="lazy" decoding="async"></button></article>
      <div class="ob-pair">${plate(P.rma)}${plate(P.petal,"low")}${plate(P.urc)}${plate(P.kokua,"low")}</div>
      ${a?`<article class="ob-lead last"><button class="ph rise" type="button" data-open="anteres" tabindex="-1" aria-hidden="true" style="--ar:4/1"><img src="${a.img}" alt="" loading="lazy" decoding="async" style="object-position:70% 50%"></button><div class="rise">${words(a)}</div><div class="rise">${rest(a)}</div></article>`:""}</div></section>`},
  tail(d){return`<section class="ob-end watch" id="w-contact"><picture><source media="(max-aspect-ratio:4/5)" srcset="${D}suns-p.webp"><img src="${D}suns.webp" alt="" loading="lazy" decoding="async"></picture><div class="ob-w">
    <h2 class="wd-h rise">Let’s build something.</h2><p class="rise">I’m looking for a Summer 2027 robotics or autonomy internship. LinkedIn is the fastest way to reach me.</p>
    <div class="wd-act rise"><a class="wd-btn on" href="${d.linkedin}" target="_blank" rel="noopener">LinkedIn</a><a class="wd-btn" href="${d.github}" target="_blank" rel="noopener">GitHub</a><a class="wd-btn" href="${d.resume}">Resume</a></div>
    <p class="ob-note rise">The ships are Kōlea and Mōlī, named for the golden plover and the albatross that cross the Pacific to Hawaiʻi.</p></div></section>`},
  overlay,
  paint(s){
    alt=alt&&alt.isConnected?alt:q(".ob-alt");dock=dock&&dock.isConnected?dock:q(".ob-dock");if(!alt||REDUCE)return;const at=when(s.p/.86);
    alt.style.opacity=(sm(.335,.39,at)*(1-sm(.72,.78,at))).toFixed(3);const t=say(height(at));if(t!==said){said=t;alt.textContent=t}
    const k=sm(.94,.985,at);dock.style.opacity=k.toFixed(3);dock.style.visibility=k>.02?"visible":"hidden";
    const c=q(".wd-hero .wd-copy .wd-lead");if(c)c.style.visibility=s.p>.15?"hidden":"visible";
  },
  leave(){said="";alt=dock=null}
};
ncWorld(world);
/* Between two frames the engine cross-fades, which doubles a bright sun if you stop halfway. Once the scroll rests, ease on to the nearest whole frame. */
const film=world.player,cut=film.draw;let last=-1,off=0;
film.draw=(g,W,H,at,zoom,ox)=>{
  const x=clamp(at)*(FR-1),still=Math.abs(x-last)<.004;last=x;off+=((still?Math.round(x)-x:0)-off)*(still?.14:.3);
  return cut(g,W,H,(x+off)/(FR-1),zoom,ox);
};
})();
