/* Convergence: a fifth universe with its own photo-led layout.
   - The hero is New York with the same New York flipped above it. They drift together as you scroll until the spires touch,
     and the windows light up outward from that point. The interlude repeats it downtown at blue hour; the page ends on one city at sunrise.
   - Every section below is built from the text already in index.html, so there is one place to edit.
   cv-fx.js draws the scenes; this file decides where everything is. Paced by ncPerf like the other heroes.
   Without WebGL2, in Lite mode or with reduced motion, the same photographs are placed as plain images. */
(function(){
"use strict";
const root=document.documentElement,$=id=>document.getElementById(id),hero=$("cvHero");if(!hero)return;
const REDUCE=matchMedia("(prefers-reduced-motion: reduce)").matches,DIR="assets/img/converge/";
const on=()=>root.dataset.skin==="converge",lite=()=>window.ncLite&&ncLite();
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),sm=(a,b,v)=>{v=clamp((v-a)/(b-a));return v*v*(3-2*v)};
const q=(s,e=document)=>e.querySelector(s),html=(e,s="")=>{const n=q(s,e);return n?n.innerHTML:""};
const up=q(".cv-up",hero),low=q(".cv-low",hero),stage=q(".cv-stage",hero),title=q(".cv-title",hero),lead=q(".cv-lead",hero),dark=q(".cv-dark",hero),foot=q(".cv-foot",hero);
let built=false,meet=null,fxOn=false,raf=0,last=0,t=0,vis=true,mvis=false,mx=0,dx=0,ps=-1,ms=-1,lastW=0;

/* ---------- sections ---------- */
const ORDER={raar:{full:1,pos:"50% 50%"},rma:{ar:"16/10"},petal:{flip:1,ar:"4/3"},urc:{ar:"4/5",pos:"50% 60%"},kokua:{flip:1,ar:"16/9",pos:"32% 50%"},anteres:{full:1,pos:"70% 50%"}};
const shot=(id,src,alt,o)=>`<button class="cv-shot part" type="button" data-open="${id}" aria-label="Open project: ${alt}"><span class="cv-ph" style="--ar:${o.ar||"3/2"}"><img src="${src}" alt="" loading="lazy" decoding="async" style="object-position:${o.pos||"50% 50%"}"></span></button>`;
function scene(p){
  const id=p.dataset.case,o=ORDER[id]||{},img=q(".art img",p),c=window.CV_CASES&&CV_CASES.find(x=>x.id===id),h=q(".body h3",p).textContent;
  const text=`<h3>${h}</h3><p class="org">${c?`${c.org}<br>${c.role}, ${c.dates}`:""}</p>`,
    more=`<p>${q(".body > p",p).innerHTML}</p><div class="tags">${[...p.querySelectorAll(".tags span:not(.hl)")].map(s=>`<span>${s.textContent}</span>`).join("")}</div><button class="cv-btn" type="button" data-open="${id}" aria-label="Open the case file: ${h}">Read the full project</button>`;
  const ph=shot(id,img.getAttribute("src"),h,o);
  return o.full?`<article class="cv-scene full">${ph}<div class="wrap row"><div class="txt rise">${text}</div><div class="txt rise">${more}</div></div></article>`
    :`<article class="cv-scene${o.flip?" flip":""}"><div class="wrap row">${ph}<div class="txt rise">${text}${more}</div></div></article>`;
}
function build(){
  if(built)return;built=true;
  const slides=[...new Map([...document.querySelectorAll("#carousel .slide")].map(s=>[s.dataset.no,s])).values()].sort((a,b)=>b.dataset.no.localeCompare(a.dataset.no)).map(s=>{ // newest first; the carousel clones its slides, so keep one of each
    const id=s.dataset.case,open=!!q("[data-track]",s),tag=id?"button":open?"a":"div";
    const name=open?"Summer 2027":q("h3",s).textContent,role=open?"Open slot":q(".role",s).textContent,when=open?"Next":q(".when",s).textContent;
    const line=open?"Looking for a robotics or autonomy internship.":q(".line",s).textContent;
    return `<${tag} class="cv-row rise"${id?` type="button" data-open="${id}"`:open?' href="#cv-contact"':""}><span class="when">${when}</span><span><b>${name}</b><span class="role">${role}</span>${line}${id?'<br><span class="go">Read the project</span>':open?'<br><span class="go">Get in touch</span>':""}</span></${tag}>`}).join("");
  const facts=[...document.querySelectorAll("#hero .facts li")].map(l=>`<li>${l.textContent}</li>`).join("");
  const panels=[...document.querySelectorAll(".comic-page .panel[data-case]")];
  $("cvTop").innerHTML=`
  <section class="cv-intro"><div class="wrap">
    <div class="rise"><p class="big">${html(document,"#hero .lede")}</p><ul>${facts}</ul></div>
    <figure class="part"><span class="cv-ph"><img src="assets/img/nasa-armstrong.webp" alt="Nathan pointing up at the NASA Armstrong Flight Research Center sign" loading="lazy" decoding="async"></span><figcaption>NASA Armstrong, Fall 2026</figcaption></figure>
  </div></section>
  <section class="cv-work" id="cv-work"><div class="cols">
    <div class="side"><img src="${DIR}street.webp" alt="The Manhattan Bridge seen down a brick street in Brooklyn" loading="lazy" decoding="async"></div>
    <div class="list"><h2 class="cv-h rise">Work</h2><div class="rows">${slides}</div></div>
  </div></section>
  <section class="cv-meet" id="cvMeet" aria-label="Two aircraft closing on each other in midair"><div class="pin">
    <img class="half a" alt="" decoding="async"><img class="half b" alt="" decoding="async"><i data-fx hidden></i>
    <p>Two aircraft, closing<br>on each other in midair.</p><div class="end"></div></div></section>
  <section class="cv-proj" id="cv-projects">${panels.map((p,i)=>i?scene(p):`<div class="wrap" style="padding-bottom:clamp(2rem,4vw,3.4rem)"><h2 class="cv-h rise">Projects</h2></div>`+scene(p)).join("")}</section>`;
  $("cvEnd").innerHTML=`
  <section class="cv-contact" id="cv-contact"><img src="${DIR}sunrise.webp" alt="" loading="lazy" decoding="async"><div class="wrap">
    <h2 class="cv-h rise">Let’s build something.</h2>
    <p class="rise">I’m looking for a Summer 2027 robotics or autonomy internship. LinkedIn is the fastest way to reach me.</p>
    <div class="cv-act rise"><a class="cv-btn on" href="https://www.linkedin.com/in/nathan-chong-378248346/" target="_blank" rel="noopener">LinkedIn</a><a class="cv-btn" href="https://github.com/hawaii-nc" target="_blank" rel="noopener">GitHub</a><a class="cv-btn" href="resume (3).pdf">Resume</a></div>
  </div></section>`;
  meet=$("cvMeet");
  document.querySelectorAll("#cvTop .rise,#cvTop .part,#cvEnd .rise").forEach(e=>seen.observe(e));
  seenM.observe(meet);
}
const seen=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){seen.unobserve(e.target);e.target.classList.add("in")}}),{threshold:.12,rootMargin:"0px 0px -6% 0px"});
const seenM=new IntersectionObserver(([e])=>{mvis=e.isIntersecting;kick()});
new IntersectionObserver(([e])=>{vis=e.isIntersecting;kick()}).observe(hero);

/* links and project buttons */
const MAP={"#missions":"cv-work","#projects":"cv-projects","#contact":"cv-contact","#cv-work":"cv-work","#cv-projects":"cv-projects","#cv-contact":"cv-contact"};
const goTo=(h,b)=>{const e=$(MAP[h]);if(e)e.scrollIntoView({behavior:b||(REDUCE?"auto":"smooth"),block:"start"});return !!e};
document.addEventListener("click",e=>{
  if(!on())return;
  const o=e.target.closest("[data-open]");if(o&&window.openCase){openCase(o.dataset.open);return}
  const a=e.target.closest('a[href^="#"]');if(a&&goTo(a.getAttribute("href")))e.preventDefault();
});

/* ---------- the two cities ---------- */
const small=()=>innerWidth*Math.min(2,devicePixelRatio||1)<1300;
/* Where the lower city sits: its spire tip is `gap` (a fraction of the height) below the middle. The upper one is the mirror image.
   The picture is wide enough to fill the screen and tall enough to reach the bottom edge once the spires touch. */
function place(n,w,h,gap,zoom){
  const s=cvFX.scenes[n],W1=h*.5/(s.asp-s.geo[1])*1.02,W0=Math.max(w*(fxOn?s.fit:1.03),W1)*zoom,
    x=W0<w?w-W0:clamp(w/2-s.geo[0]*W0,w-W0*.992,-W0*.008); // the drawn scene continues the skyline past its edges, plain images cannot
  return{x,y:h*(.5+gap)-s.geo[1]*W0,w:W0,asp:s.asp};
}
function plain(n,a,b,L,h){ // the same placement with ordinary images
  const src=DIR+n+(small()?"-sm":"")+".webp";for(const e of[a,b])if(e.getAttribute("src")!==src)e.src=src;
  a.style.cssText=`left:${L.x}px;top:${L.y}px;width:${L.w}px`;b.style.cssText=`left:${L.x}px;top:${h-L.y-L.asp*L.w}px;width:${L.w}px;transform:scaleY(-1)`;
}
const res=()=>Math.min(1.75,devicePixelRatio||1)*(window.ncPerf?ncPerf.res("hero"):1);
function fxSync(){
  fxOn=!!window.cvFX&&cvFX.state==="ok"&&!lite()&&!REDUCE;root.classList.toggle("cv-gl",fxOn);
  if(!fxOn){if(meet)meet.firstElementChild.classList.remove("gl");const c=q("canvas.cv-fx");if(c)c.remove()}
}
document.addEventListener("cvfx",()=>{fxSync();kick()});
document.addEventListener("litechange",()=>{if(on()){fxSync();start()}});

/* ---------- frame ---------- */
const prog=e=>{const r=e.getBoundingClientRect();return clamp(-r.top/Math.max(1,r.height-innerHeight))};
const ease=(a,b,dt)=>a<0?b:a+(b-a)*(1-Math.exp(-dt*6.5)); // scrolling is followed softly, so a wheel click never jerks the cities
function paint(dt){
  dx+=(mx-dx)*Math.min(1,dt*2);
  if(vis){
    const w=stage.clientWidth,h=stage.clientHeight,raw=REDUCE?0:prog(hero);ps=REDUCE?0:ease(ps,raw,dt);if(Math.abs(raw-ps)>.6)ps=raw;const p=ps;
    const k=clamp((1-Math.exp(-t/30))*.14*(1-sm(0,.2,p))+sm(0,.56,p)),gap=(w<=700?.15:.118)*(1-k);
    const L=place("midtown",w,h,gap+(REDUCE?0:Math.sin(t*.3)*.0012*(1-k)),1+.1*k),rip=sm(.55,.84,p),touch=sm(.5,.585,p)*(1-.35*sm(.7,.95,p));
    if(fxOn){cvFX.host(stage);cvFX.draw("midtown",{W:w,H:h,dpr:res(),t,k,rip,touch,depth:dx,...L})}else plain("midtown",low,up,L,h);
    const wd=Math.round(125-63*sm(.02,.42,p));if(wd!==lastW){lastW=wd;title.style.setProperty("--w",wd+"%")}
    title.style.opacity=1-sm(.27,.42,p);foot.style.opacity=lead.style.opacity=1-sm(.08,.24,p);lead.style.pointerEvents=p>.2?"none":"";
    dark.style.opacity=(sm(.84,1,p)*.5).toFixed(3);
  }
  if(mvis&&meet){
    const pin=meet.firstElementChild,w=pin.clientWidth,h=pin.clientHeight,raw=REDUCE?.2:prog(meet);ms=REDUCE?raw:ease(ms,raw,dt);if(Math.abs(raw-ms)>.6)ms=raw;const p=ms;
    const k=sm(0,.6,p),L=place("downtown",w,h,.2*(1-k),1+.08*k),gl=fxOn&&cvFX.ready.downtown&&!(vis&&hero.getBoundingClientRect().bottom>0);
    if(fxOn)cvFX.need("downtown").catch(()=>{});
    pin.classList.toggle("gl",!!gl);
    if(gl){cvFX.host(pin);cvFX.draw("downtown",{W:w,H:h,dpr:res(),t,k,rip:.12+.88*sm(.58,.86,p),touch:sm(.53,.62,p)*(1-.35*sm(.72,.95,p)),depth:dx,...L})}else plain("downtown",q(".half.b",pin),q(".half.a",pin),L,h);
    meet.style.setProperty("--w",Math.round(120-52*sm(0,.44,p))+"%");meet.style.setProperty("--o",(1-sm(.3,.45,p)).toFixed(3));meet.style.setProperty("--e",(sm(.84,1,p)*.55).toFixed(3));
  }
  root.classList.toggle("cv-past",scrollY>hero.offsetHeight-90);
}
function loop(now){
  raf=0;if(!on()||document.hidden)return;
  if(now-last>=(window.ncPerf?ncPerf.minDt("hero"):16)){const dt=Math.min(.05,(now-last)/1000);last=now;t+=dt;paint(dt)}
  if((vis||mvis)&&!REDUCE)raf=requestAnimationFrame(loop);
}
function kick(){if(!on())return;if(REDUCE){paint(0);return}if(!raf){last=performance.now()-20;raf=requestAnimationFrame(loop)}}
function start(){
  if(!on()){root.classList.remove("cv-past");return}
  build();if(!REDUCE&&!lite()&&cvFX.state==="idle")cvFX.load();
  fxSync();paint(0);kick();
}
addEventListener("resize",()=>{if(on())kick()});
addEventListener("scroll",()=>{if(on())kick()},{passive:true});
document.addEventListener("visibilitychange",kick);
document.addEventListener("skinchange",()=>{t=0;ps=ms=-1;start()});
addEventListener("pointermove",e=>{if(e.pointerType==="mouse")mx=e.clientX/innerWidth*2-1},{passive:true});
start();
if(on()&&MAP[location.hash])requestAnimationFrame(()=>goTo(location.hash,"instant"));
})();
