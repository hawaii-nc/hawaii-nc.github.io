/* Convergence: a fifth universe with its own film-led layout.
   - The hero is a rendered film scrubbed by scroll (cv-film.js): New York at dusk, a second New York coming down through the cloud,
     the two spires touching, and light that fills the screen and fades into the work. Ash hangs in the air and slows to a stop before the touch.
   - The interlude looks up at the other city from the street; the page ends on one real sunrise.
   - Every section below is built from the text already in index.html, so there is one place to edit.
   Paced by ncPerf like the other heroes. Lite mode loads a quarter of the frames; reduced motion gets a still. */
(function(){
"use strict";
const root=document.documentElement,$=id=>document.getElementById(id),hero=$("cvHero");if(!hero)return;
const REDUCE=matchMedia("(prefers-reduced-motion: reduce)").matches,DIR="assets/img/converge/";
const on=()=>root.dataset.skin==="converge",lite=()=>window.ncLite&&ncLite();
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),sm=(a,b,v)=>{v=clamp((v-a)/(b-a));return v*v*(3-2*v)};
const q=(s,e=document)=>e.querySelector(s),html=(e,s="")=>{const n=q(s,e);return n?n.innerHTML:""};
const pic=q(".cv-still",hero),cvs=q(".cv-film",hero),g=cvs.getContext("2d",{alpha:false}),stage=q(".cv-stage",hero),title=q(".cv-title",hero),lead=q(".cv-lead",hero),dark=q(".cv-dark",hero),foot=q(".cv-foot",hero);
let built=false,meet=null,raf=0,last=0,t=0,vis=true,mvis=false,mx=0,dx=0,ps=-1,ms=-1,lastW=0;

/* ---------- sections ---------- */
const ORDER={raar:{full:1,ar:"1200/362",pos:"50% 50%"},rma:{ar:"16/10"},petal:{flip:1,ar:"4/3"},urc:{ar:"4/5",pos:"50% 60%"},kokua:{flip:1,ar:"16/9",pos:"32% 50%"},anteres:{full:1,ar:"4/1",pos:"70% 50%"}};
const shot=(id,src,alt,o)=>`<button class="cv-shot part" type="button" data-open="${id}" aria-label="Open project: ${alt}"><span class="cv-ph" style="--ar:${o.ar||"3/2"}"><img src="${src}" alt="" loading="lazy" decoding="async" style="object-position:${o.pos||"50% 50%"}"></span></button>`;
function scene(p){
  const id=p.dataset.case,o=ORDER[id]||{},img=q(".art img",p),c=window.CV_CASES&&CV_CASES.find(x=>x.id===id),h=q(".body h3",p).textContent;
  const text=`<h3>${h}</h3><p class="org">${c?`${c.org}<br>${c.role}, ${c.dates}`:""}</p>`,
    more=`<p>${q(".body > p",p).innerHTML}</p><div class="tags">${[...p.querySelectorAll(".tags span:not(.hl)")].map(s=>`<span>${s.textContent}</span>`).join("")}</div><button class="cv-btn" type="button" data-open="${id}" aria-label="Open the case file: ${h}">Read the full project</button>`;
  const ph=shot(id,img.getAttribute("src"),h,o);
  return o.full?`<article class="cv-scene full"><div class="wrap">${ph}</div><div class="wrap row"><div class="txt rise">${text}</div><div class="txt rise">${more}</div></div></article>`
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
    <picture><source media="(max-aspect-ratio:4/5)" srcset="${DIR}street-up-p.webp"><img src="${DIR}street-up.webp" alt="" loading="lazy" decoding="async"></picture>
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

/* ---------- the film ---------- */
const still=()=>{const src=cvFilm.still(REDUCE?34:0);if(pic.getAttribute("src")!==src)pic.src=src};
const film=()=>{if(!REDUCE)cvFilm.load(lite(),kick)};
document.addEventListener("litechange",()=>{if(on())start()});
/* ash: a few flakes at different depths. `run` is how much time is passing: it falls to nothing just before the touch */
const ASH=Array.from({length:54},(_,i)=>{const r=n=>{const v=Math.sin(i*127.1+n*311.7)*43758.5453;return v-Math.floor(v)};return{x:r(1),y:r(2),z:.25+r(3)**2.4*1.9,a:r(4)*6.3,s:.6+r(5)*.8,o:.25+r(6)*.5}});
let ashT=0;
function ash(w,h,p,k){
  if(k<=0)return;g.fillStyle="#E9D8C6";
  for(const f of ASH){
    const u=(f.x+Math.sin(ashT*.21*f.s+f.a)*.03+ashT*.0045*f.z+p*(f.x-.5)*f.z*.5)%1,v=(f.y+ashT*.011*f.z*f.s+p*(f.y-.5)*f.z*.4)%1,r=h*.0011*(.6+f.z*f.z*1.5);
    g.globalAlpha=k*f.o*Math.min(1,1.15/(f.z*f.z+.35))*.62;g.beginPath();g.ellipse((u<0?u+1:u)*w,(v<0?v+1:v)*h,r*1.5,r*(.55+.4*Math.sin(ashT*f.s+f.a)**2),f.a+ashT*.16*f.s,0,6.283);g.fill();
  }
  g.globalAlpha=1;
}
/* the light that opens where the spires meet (always the middle of the picture). It burns the sky first, like film overexposing,
   so the towers hold as silhouettes until the very end */
function light(w,h,b){
  if(b<=.002)return;const R=Math.hypot(w,h)*.56,s=.1+1.25*b;
  const fill=(op,rgb,peak)=>{const q=g.createRadialGradient(w/2,h/2,0,w/2,h/2,R);for(let i=0;i<=10;i++){const r=i/10;q.addColorStop(r,`rgba(${rgb},${(peak*Math.exp(-r*r/(s*s))).toFixed(4)})`)}
    g.globalCompositeOperation=op;g.fillStyle=q;g.fillRect(0,0,w,h)};
  fill("color-dodge","150,150,150",Math.min(1,b*1.3));fill("source-over","255,236,214",.93*b*b);
  g.globalCompositeOperation="source-over";
}

/* ---------- frame ---------- */
const prog=e=>{const r=e.getBoundingClientRect();return clamp(-r.top/Math.max(1,r.height-innerHeight))};
const ease=(a,b,dt)=>a<0?b:a+(b-a)*(1-Math.exp(-dt*6.5)); // scrolling is followed softly, so a wheel click never jerks the cities
function paint(dt){
  dx+=(mx-dx)*Math.min(1,dt*2);
  if(vis){
    const w=stage.clientWidth,h=stage.clientHeight,raw=REDUCE?0:prog(hero);ps=REDUCE?0:ease(ps,raw,dt);if(Math.abs(raw-ps)>.6)ps=raw;const p=ps;
    still();
    if(!REDUCE){
      const max=cvFilm.size,d=Math.min(devicePixelRatio||1,Math.max(max[0]/w,max[1]/h),lite()?1:2)*(window.ncPerf?ncPerf.res("hero"):1),W=Math.round(w*d),H=Math.round(h*d);
      if(cvs.width!==W||cvs.height!==H){cvs.width=W;cvs.height=H}
      const at=Math.max(p/.72,(1-Math.exp(-t/7))*.055); // the first seconds move on their own, then scrolling takes over
      if(cvFilm.draw(g,W,H,at,1.025+.03*sm(.72,.9,p),dx*.5)){
        cvs.classList.add("on");ashT+=dt*(1-.985*sm(.34,.56,p));if(!lite())ash(W,H,p,1-sm(.62,.72,p));light(W,H,sm(.66,.79,p)*(1-sm(.79,.9,p)))}
    }
    const wd=Math.round(125-45*sm(.01,.2,p));if(wd!==lastW){lastW=wd;title.style.setProperty("--w",wd+"%")}
    title.style.opacity=1-sm(.08,.2,p);lead.style.opacity=1-sm(.04,.14,p);foot.style.opacity=1-sm(.1,.3,p);lead.style.pointerEvents=p>.1?"none":"";
    dark.style.opacity=(sm(.8,.96,p)*.96).toFixed(3);
  }
  if(mvis&&meet){
    const raw=REDUCE?.2:prog(meet);ms=REDUCE?raw:ease(ms,raw,dt);if(Math.abs(raw-ms)>.6)ms=raw;const p=ms;
    meet.style.setProperty("--z",(1.09-.08*p).toFixed(4));meet.style.setProperty("--o",(sm(-.2,.12,p)*(1-sm(.5,.74,p))).toFixed(3));meet.style.setProperty("--e",(sm(.8,1,p)*.6).toFixed(3));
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
  build();still();film();paint(0);kick();
}
addEventListener("resize",()=>{if(on()){film();kick()}});
addEventListener("scroll",()=>{if(on())kick()},{passive:true});
document.addEventListener("visibilitychange",kick);
document.addEventListener("skinchange",()=>{t=0;ps=ms=-1;start()});
addEventListener("pointermove",e=>{if(e.pointerType==="mouse")mx=e.clientX/innerWidth*2-1},{passive:true});
start();
if(on()&&MAP[location.hash])requestAnimationFrame(()=>goTo(location.hash,"instant"));
})();
