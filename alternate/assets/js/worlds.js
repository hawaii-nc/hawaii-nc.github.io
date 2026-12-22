/* Worlds: the shared engine behind the film-led universes. Each world is one file (assets/js/w-<id>.js) that calls
     ncWorld({id, film:{frames,...}, vh, ... })
   plus one stylesheet (assets/css/w-<id>.css) and its images (assets/img/<id>/). The engine owns the hero film, the clock,
   links, reveals and the page text, which it reads from index.html so there is one place to edit.

   World options
     id            matches data-skin and data-world on <html>
     film          {frames, wide:[w,h], tall:[w,h], blend, blendMax}; files in assets/img/<id>/film/{d,p}/NNN.webp
     still         frame used for reduced motion (default 0)
     vh            height of the hero in vh (default 440); end: scroll position 0..1 where the film finishes (default .8)
     drift         how far the film moves by itself in the first seconds, 0..1 (default .04)
     labels        {work, projects, map, contact, where, foot} words for the nav, tracker title and footer
     hero(d)       optional inner HTML for .wd-copy; top(d) and tail(d) return the HTML above and below the tracker
     overlay(g,W,H,s)  optional live drawing over the film; s={p,t,dt,mx,my,lite}
     paint(s)      optional per-frame hook for DOM work; enter()/leave() run on switching in and out
   Sections need ids w-work, w-projects and w-contact. Add class "rise" to anything that should ease in, "watch" to anything
   whose own 0..1 scroll progress should be written to its --p variable. data-open="<case id>" opens a project file. */
(function(){
"use strict";
const root=document.documentElement,$=id=>document.getElementById(id),hero=$("wdHero");if(!hero)return;
const REDUCE=matchMedia("(prefers-reduced-motion: reduce)").matches,lite=()=>!!(window.ncLite&&ncLite());
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),sm=(a,b,v)=>{v=clamp((v-a)/(b-a));return v*v*(3-2*v)};
const q=(s,e=document)=>e.querySelector(s),stage=q(".wd-stage",hero),pic=q(".wd-still",hero),cvs=q(".wd-film",hero),g=cvs.getContext("2d",{alpha:false}),copy=q(".wd-copy",hero);
const HERO0=copy.innerHTML,W={};
let cur=null,raf=0,last=0,t=0,ps=-1,fp=-1,mx=0,my=0,sx=0,sy=0,vis=true,watch=[],DATA=null;

/* the page's own words */
function data(){
  if(DATA)return DATA;const h=(e,s)=>{const n=q(s,e);return n?n.innerHTML:""};
  const jobs=[...new Map([...document.querySelectorAll("#carousel .slide")].map(s=>[s.dataset.no,s])).values()].sort((a,b)=>b.dataset.no.localeCompare(a.dataset.no)).map(s=>{ // newest first
    const open=!!q("[data-track]",s),x=(k)=>{const n=q(k,s);return n?n.textContent.trim():""},im=q("img",s);
    return{id:s.dataset.case||"",open,name:open?"Summer 2027":x("h3"),role:open?"Open slot":x(".role"),when:open?"Next":x(".when"),line:open?"Looking for a robotics or autonomy internship.":x(".line"),logo:im?im.getAttribute("src"):""}});
  const projects=[...document.querySelectorAll(".comic-page .panel[data-case]")].map(p=>{const id=p.dataset.case,c=(window.CV_CASES||[]).find(x=>x.id===id)||{},im=q(".art img",p);
    return{id,title:q(".body h3",p).textContent.trim(),text:h(p,".body > p"),tags:[...p.querySelectorAll(".tags span:not(.hl)")].map(s=>s.textContent),org:c.org||"",role:c.role||"",dates:c.dates||"",img:im?im.getAttribute("src"):""}});
  return DATA={name:["Nathan","Chong"],lede:h(document,"#hero .lede"),facts:[...document.querySelectorAll("#hero .facts li")].map(l=>l.textContent.trim()),jobs,projects,
    photo:"../assets/img/nasa-armstrong.webp",photoAlt:"Nathan pointing up at the NASA Armstrong Flight Research Center sign",photoCap:"NASA Armstrong, Fall 2026",
    resume:"../resume (3).pdf",linkedin:"https://www.linkedin.com/in/nathan-chong-378248346/",github:"https://github.com/hawaii-nc"};
}

/* plain default sections, for a world that has not written its own */
const top0=d=>`<section class="wd-intro"><div class="wrap"><div class="rise"><p class="big">${d.lede}</p><ul>${d.facts.map(f=>`<li>${f}</li>`).join("")}</ul></div><figure class="rise"><img src="${d.photo}" alt="${d.photoAlt}" loading="lazy" decoding="async"><figcaption>${d.photoCap}</figcaption></figure></div></section>
<section class="wd-work" id="w-work"><div class="wrap"><h2 class="wd-h rise">Work</h2>${d.jobs.map(j=>{const T=j.id?"button":"a";return`<${T} class="wd-row rise" ${j.id?`type="button" data-open="${j.id}"`:'href="#contact"'}><span>${j.when}</span><span><b>${j.name}</b>${j.role}<br>${j.line}</span></${T}>`}).join("")}</div></section>
<section class="wd-proj" id="w-projects"><div class="wrap"><h2 class="wd-h rise">Projects</h2>${d.projects.map(p=>`<article class="wd-item rise"><img src="${p.img}" alt="" loading="lazy" decoding="async"><div><h3>${p.title}</h3><p class="org">${p.org}</p><p>${p.text}</p><button class="wd-btn" type="button" data-open="${p.id}" aria-label="Open the project: ${p.title}">Read the full project</button></div></article>`).join("")}</div></section>`;
const tail0=d=>`<section class="wd-contact" id="w-contact"><div class="wrap"><h2 class="wd-h rise">Let’s build something.</h2><p class="rise">I’m looking for a Summer 2027 robotics or autonomy internship. LinkedIn is the fastest way to reach me.</p><div class="wd-act rise"><a class="wd-btn on" href="${d.linkedin}" target="_blank" rel="noopener">LinkedIn</a><a class="wd-btn" href="${d.github}" target="_blank" rel="noopener">GitHub</a><a class="wd-btn" href="${d.resume}">Resume</a></div></div></section>`;

const seen=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){seen.unobserve(e.target);e.target.classList.add("in")}}),{threshold:.12,rootMargin:"0px 0px -6% 0px"});
new IntersectionObserver(([e])=>{vis=e.isIntersecting;kick()}).observe(hero);
const near=new IntersectionObserver(es=>{es.forEach(e=>{const w=watch.find(x=>x.e===e.target);if(w)w.on=e.isIntersecting});kick()});

function build(w){
  const d=data(),L=w.labels||{};
  copy.innerHTML=w.hero?w.hero(d):HERO0;$("wdTop").innerHTML=(w.top||top0)(d);$("wdEnd").innerHTML=(w.tail||tail0)(d);
  /* pictures taken from the page's text get their real size, so the page never jumps when they load */
  const dim={};document.querySelectorAll(".src img[width]").forEach(i=>dim[i.getAttribute("src")]=i);
  document.querySelectorAll(".wd img:not([width])").forEach(i=>{const o=dim[i.getAttribute("src")];if(o){i.width=o.getAttribute("width");i.height=o.getAttribute("height")}});
  document.querySelectorAll(".sk-world[data-w]").forEach(e=>{e.textContent=L[e.dataset.w]||e.dataset.d});
  hero.style.height=REDUCE?"":(w.vh||440)+"vh";
  document.querySelectorAll("#wdTop .rise,#wdEnd .rise").forEach(e=>seen.observe(e));
  near.disconnect();watch=[...document.querySelectorAll("#wdTop .watch,#wdEnd .watch")].map(e=>({e,p:-1,on:false}));watch.forEach(x=>near.observe(x.e));
}
const MAP={"#missions":"w-work","#projects":"w-projects","#contact":"w-contact","#w-work":"w-work","#w-projects":"w-projects","#w-contact":"w-contact"};
const goTo=(h,b)=>{const e=$(MAP[h]);if(e)e.scrollIntoView({behavior:b||(REDUCE?"auto":"smooth"),block:"start"});return!!e};
document.addEventListener("click",e=>{
  if(!cur)return;const o=e.target.closest("[data-open]");if(o&&window.openCase){openCase(o.dataset.open);return}
  const a=e.target.closest('a[href^="#"]');if(a&&goTo(a.getAttribute("href")))e.preventDefault();
});

const prog=e=>{const r=e.getBoundingClientRect();return clamp(-r.top/Math.max(1,r.height-innerHeight))},pass=e=>{const r=e.getBoundingClientRect();return clamp((innerHeight-r.top)/(innerHeight+r.height))};
const ease=(a,b,dt)=>a<0||Math.abs(a-b)>.6?b:a+(b-a)*(1-Math.exp(-dt*6.5)); // scrolling is followed softly, so a wheel click never jerks the camera
function paint(dt){
  const w=cur;sx+=(mx-sx)*Math.min(1,dt*2);sy+=(my-sy)*Math.min(1,dt*2);
  const s={p:0,t,dt,mx:sx,my:sy,lite:lite(),sm,clamp};
  if(vis){
    const cw=stage.clientWidth,ch=stage.clientHeight;ps=REDUCE?0:ease(ps,prog(hero),dt);s.p=ps;
    if(!REDUCE&&w.player){
      const m=w.player.size,d=Math.min(devicePixelRatio||1,Math.max(m[0]/cw,m[1]/ch),s.lite?1:2)*(window.ncPerf?ncPerf.res("hero"):1),X=Math.round(cw*d),Y=Math.round(ch*d);
      if(cvs.width!==X||cvs.height!==Y){cvs.width=X;cvs.height=Y}
      // the film comes to rest on a whole frame, so a stopped page is never two pictures at once; the slow opening drift fades all the way instead
      const n=w.player.frames-1,to=Math.min(1,prog(hero)/(w.end||.8)),idle=(1-Math.exp(-t/7))*(w.drift??.04);
      fp=ease(fp,Math.round(to*n)/n,dt);s.at=Math.max(fp,idle);
      if(w.player.draw(g,X,Y,s.at,1.03,sx*.5,fp>idle?.5:1)){cvs.classList.add("on");if(w.overlay)w.overlay(g,X,Y,s)}
    }
    hero.style.setProperty("--p",ps.toFixed(4));
  }
  for(const x of watch)if(x.on){x.p=REDUCE?.5:ease(x.p,x.e.offsetHeight>innerHeight*1.2?prog(x.e):pass(x.e),dt);x.e.style.setProperty("--p",x.p.toFixed(4))}
  if(w.paint)w.paint(s);
  root.classList.toggle("wd-past",scrollY>hero.offsetHeight-90);
}
function loop(now){
  raf=0;if(!cur||document.hidden)return;
  if(now-last>=(window.ncPerf?ncPerf.minDt("hero"):16)){const dt=Math.min(.05,(now-last)/1000);last=now;t+=dt;paint(dt)}
  if((vis||watch.some(x=>x.on))&&!REDUCE)raf=requestAnimationFrame(loop);
}
function kick(){if(!cur)return;if(REDUCE){paint(0);return}if(!raf){last=performance.now()-20;raf=requestAnimationFrame(loop)}}
function start(){
  const w=W[root.dataset.world]||null;
  if(cur&&cur!==w){if(cur.leave)cur.leave();if(cur.player)cur.player.drop();cvs.classList.remove("on")}
  if(!w){cur=null;root.classList.remove("wd-past");return}
  if(cur!==w){cur=w;t=0;ps=fp=-1;build(w);if(w.enter)w.enter()}
  if(w.player){pic.src=w.player.still(REDUCE?w.still||0:0);if(!REDUCE)w.player.load(lite(),kick)}
  paint(0);kick();
}
window.ncWorld=function(w){W[w.id]=w;if(w.film)w.player=ncFilm({dir:`assets/img/${w.id}/film`,...w.film});if(root.dataset.world===w.id){start();if(MAP[location.hash])requestAnimationFrame(()=>goTo(location.hash,"instant"))}};
window.ncWorld.tools={sm,clamp,REDUCE};
document.addEventListener("skinchange",start);
document.addEventListener("litechange",()=>{if(cur)start()});
document.addEventListener("visibilitychange",kick);
addEventListener("resize",()=>{if(cur){if(cur.player&&!REDUCE)cur.player.load(lite(),kick);kick()}});
addEventListener("scroll",kick,{passive:true});
addEventListener("pointermove",e=>{if(e.pointerType==="mouse"){mx=e.clientX/innerWidth*2-1;my=e.clientY/innerHeight*2-1}},{passive:true});
})();
