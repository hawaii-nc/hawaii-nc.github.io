/* Convergence: a fifth universe with its own photo-led layout.
   - The hero is one picture cut into layers (sky, inverted city, city, loose rocks) in assets/img/converge.
     The upper city sinks by itself over about a minute, and scrolling brings the two together.
   - Every section below is built from the text already in index.html, so there is one place to edit.
   Paced by ncPerf like the other heroes; reduced motion gets a single still frame and normal scrolling. */
(function(){
"use strict";
const root=document.documentElement,$=id=>document.getElementById(id),hero=$("cvHero");if(!hero)return;
const REDUCE=matchMedia("(prefers-reduced-motion: reduce)").matches,DIR="assets/img/converge/";
const on=()=>root.dataset.skin==="converge",lite=()=>window.ncLite&&ncLite();
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),sm=(a,b,v)=>{v=clamp((v-a)/(b-a));return v*v*(3-2*v)};
const q=(s,e=document)=>e.querySelector(s),html=(e,s="")=>{const n=q(s,e);return n?n.innerHTML:""};
const up=q(".cv-up",hero),low=q(".cv-low",hero),world=q(".cv-world",hero),stage=q(".cv-stage",hero),title=q(".cv-title",hero),
  lead=q(".cv-lead",hero),glow=q(".cv-glow",hero),dark=q(".cv-dark",hero),cvs=q(".cv-debris",hero),glc=q(".cv-skygl",hero);
let built=false,meet=null,ctx=null,sky=null,rocks=null,W=0,H=0,dpr=1,wx=0,ww=0,wh=0,mob=false;
let raf=0,last=0,t=0,vis=true,mvis=false,mx=0,px=0,bits=[],lastW=0;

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
    <div class="half a" aria-hidden="true"><img src="${DIR}skyline.webp" alt="" loading="lazy" decoding="async"></div>
    <div class="half b" aria-hidden="true"><img src="${DIR}skyline.webp" alt="" loading="lazy" decoding="async"></div>
    <p>Two aircraft, closing<br>on each other in midair.</p><div class="end"></div></div></section>
  <section class="cv-proj" id="cv-projects">${panels.map((p,i)=>i?scene(p):`<div class="wrap" style="padding-bottom:clamp(2rem,4vw,3.4rem)"><h2 class="cv-h rise">Projects</h2></div>`+scene(p)).join("")}</section>`;
  $("cvEnd").innerHTML=`
  <section class="cv-contact" id="cv-contact"><img src="${DIR}dusk.webp" alt="" loading="lazy" decoding="async"><div class="wrap">
    <h2 class="cv-h rise">Let’s build something.</h2>
    <p class="rise">I’m looking for a Summer 2027 robotics or autonomy internship. LinkedIn is the fastest way to reach me.</p>
    <div class="cv-act rise"><a class="cv-btn on" href="https://www.linkedin.com/in/nathan-chong-378248346/" target="_blank" rel="noopener">LinkedIn</a><a class="cv-btn" href="https://github.com/hawaii-nc" target="_blank" rel="noopener">GitHub</a><a class="cv-btn" href="resume (3).pdf">Resume</a></div>
  </div></section>`;
  meet=$("cvMeet");
  document.querySelectorAll("#cvTop .rise,#cvTop .part,#cvEnd .rise").forEach(e=>seen.observe(e));
  seenM.observe(meet);
}
const seen=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add("in");seen.unobserve(e.target)}}),{threshold:.12,rootMargin:"0px 0px -6% 0px"});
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

/* ---------- sky: two offset copies of the same clouds flowing and cross-fading, so they never stop or jump ---------- */
function initSky(){
  if(sky!==null||REDUCE||lite())return;sky=false;
  const g=glc.getContext("webgl",{alpha:false,antialias:false,powerPreference:"low-power"});if(!g)return;
  const sh=(k,s)=>{const o=g.createShader(k);g.shaderSource(o,s);g.compileShader(o);return o};
  const pr=g.createProgram();
  g.attachShader(pr,sh(g.VERTEX_SHADER,"attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}"));
  g.attachShader(pr,sh(g.FRAGMENT_SHADER,`precision mediump float;varying vec2 v;uniform sampler2D s;uniform float t;
    vec3 k(float f){float h=max(0.,.93-v.y);vec2 d=vec2(.075*h+.006,(.5-v.x)*0.+.012*sin(v.x*7.+v.y*5.)*h);
      return texture2D(s,clamp(v-d*(f-.5)*1.6,.002,.998)).rgb;}
    void main(){float a=fract(t),b=fract(t+.5);gl_FragColor=vec4(mix(k(a),k(b),abs(a*2.-1.)),1.);}`));
  g.linkProgram(pr);if(!g.getProgramParameter(pr,g.LINK_STATUS))return;
  g.useProgram(pr);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);
  const l=g.getAttribLocation(pr,"p");g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
  const im=q(".cv-sky",hero),go=()=>{
    glc.width=1280;glc.height=507;g.viewport(0,0,1280,507);
    g.bindTexture(g.TEXTURE_2D,g.createTexture());g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);
    try{g.texImage2D(g.TEXTURE_2D,0,g.RGB,g.RGB,g.UNSIGNED_BYTE,im)}catch(e){return} // file:// can refuse the texture; the still sky stays
    for(const[a,b]of[[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]])g.texParameteri(g.TEXTURE_2D,a,b);
    const u=g.getUniformLocation(pr,"t");sky=s=>{g.uniform1f(u,s/46);g.drawArrays(g.TRIANGLES,0,3)};
    glc.addEventListener("webglcontextlost",()=>{sky=false;glc.classList.remove("on")});
    sky(0);glc.classList.add("on");
  };
  im.complete&&im.naturalWidth?go():im.addEventListener("load",go,{once:true});
}

/* ---------- debris: real rock cut-outs falling from the tips of the hanging masses ---------- */
const TIPS=[[.12,.6],[.128,.58],[.322,.62],[.326,.61],[.388,.48],[.474,.47],[.477,.47],[.57,.42],[.77,.5],[.005,.6]]; // x, y in the picture
const rnd=(a,b)=>a+Math.random()*(b-a);
function spawn(b,first){
  const T=TIPS[Math.random()*TIPS.length|0],near=Math.random()<.1,dust=!near&&Math.random()<.45;
  Object.assign(b,{x:T[0]+rnd(-.012,.012),y0:T[1]+rnd(-.05,.01),f:first?rnd(0,.3):0,v:first?rnd(.012,.05):0,g:rnd(.006,.014)*(near?2.4:1),k:Math.random()*8|0,
    s:dust?rnd(.06,.16):near?rnd(1.6,2.8):rnd(.35,1)*rnd(.6,1.1),a:rnd(0,6.3),w:rnd(-.7,.7),dx:rnd(-.003,.003),dust,near});
  if(near)b.x+=rnd(-.08,.08);return b;
}
function resize(){
  const r=stage.getBoundingClientRect();if(!r.width)return;
  W=r.width;H=r.height;mob=W<=700;const w=world.getBoundingClientRect();ww=w.width;wh=w.height;wx=w.left-r.left-px;
  dpr=Math.min(1.5,devicePixelRatio||1)*(window.ncPerf?ncPerf.res("hero"):1);cvs.width=Math.round(W*dpr);cvs.height=Math.round(H*dpr);
  const n=REDUCE?0:mob?26:64;while(bits.length<n)bits.push(spawn({},true));bits.length=n;
}
function debris(dt,k,su,ty,fade){
  const g=ctx;g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,W,H);if(!rocks||fade<=0)return;
  const u=ww/1920,cw=rocks.height,vmax=mob?.14:.12;
  for(const b of bits){
    b.v=Math.min(vmax,b.v+b.g*dt);b.f+=b.v*dt*(1+k);b.x+=b.dx*dt;b.a+=b.w*dt;
    const y=(b.y0+ty)*su*wh+b.f*wh,x=wx+px*1.5+(.5+(b.x-.5)*(1+(su-1)*.9))*ww,land=b.near?1.05:.76;
    if(y>wh*land){spawn(b);continue}
    if(x<-60||x>W+60)continue;
    const al=Math.min(1,b.f*22)*(b.near?1:clamp((land-y/wh)*12))*fade,s=cw*b.s*u;
    g.globalAlpha=al*(b.near?.8:1);
    if(b.dust){g.fillStyle="#241d17";g.fillRect(x,y,Math.max(1,s*.3),Math.max(1,s*.36));continue}
    g.save();g.translate(x,y);g.rotate(b.a);g.drawImage(rocks,b.k*cw,0,cw,cw,-s/2,-s/2,s,s);g.restore();
  }
  g.globalAlpha=1;
}

/* ---------- frame ---------- */
const prog=e=>{const r=e.getBoundingClientRect();return clamp(-r.top/Math.max(1,r.height-innerHeight))};
function paint(dt){
  if(vis){
    const p=REDUCE?0:prog(hero),k=REDUCE?.3:clamp((1-Math.exp(-t/26))*.34*(1-p)+sm(0,.86,p));
    const ty=-.055*(1-Math.min(1,k/.4))*1.5,su=1+Math.max(0,k-.12)*.56,sl=1+k*.2,bob=REDUCE?0:Math.sin(t*.35)*.0016;
    px+=((mx*-14)-px)*Math.min(1,dt*3);
    world.style.setProperty("--fx",px.toFixed(1)+"px");
    // each layer's own height is a fraction of the picture, so percentages are scaled back up; y shift happens before the scale
    up.style.transform=`scale(${su.toFixed(4)}) translate3d(${(px*.5).toFixed(1)}px,${((ty+bob)*150).toFixed(3)}%,0)`;
    low.style.transform=`scale(${sl.toFixed(4)})`;
    const w=Math.round(125-63*sm(.1,.95,k));if(w!==lastW){lastW=w;title.style.setProperty("--w",w+"%")}
    title.style.opacity=1-sm(.52,.72,p);lead.style.opacity=1-sm(.12,.34,p);lead.style.pointerEvents=p>.3?"none":"";
    glow.style.opacity=(.12*k+.88*sm(.55,.84,p)).toFixed(3);dark.style.opacity=sm(.82,1,p).toFixed(3);
    if(sky)sky(t);
    if(ctx)debris(dt,k,su,ty,1-sm(.7,.9,p));
  }
  if(mvis&&meet){
    const p=REDUCE?.45:prog(meet),k=sm(0,.78,p);
    meet.style.setProperty("--ty",(-46+k*51).toFixed(2)+"%");meet.style.setProperty("--w",Math.round(120-58*k)+"%");
    meet.style.setProperty("--o",(1-sm(.4,.6,p)).toFixed(3));meet.style.setProperty("--e",sm(.86,1,p).toFixed(3));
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
  hero.querySelectorAll("img[data-src]").forEach(i=>{i.src=i.dataset.src;i.removeAttribute("data-src")});
  build();ctx=ctx||cvs.getContext("2d");
  if(!rocks&&!REDUCE){const i=new Image();i.onload=()=>rocks=i;i.src=DIR+"rocks.webp"}
  initSky();resize();paint(0);kick();
}
addEventListener("resize",()=>{if(on()){resize();kick()}});
addEventListener("scroll",()=>{if(on()){if(!raf)paint(0);kick()}},{passive:true});
document.addEventListener("visibilitychange",kick);
document.addEventListener("qualitychange",()=>{if(on())resize()});
document.addEventListener("skinchange",()=>{t=0;start()});
stage.addEventListener("pointermove",e=>{if(e.pointerType==="mouse")mx=e.clientX/innerWidth*2-1});
start();
if(on()&&MAP[location.hash])requestAnimationFrame(()=>goTo(location.hash,"instant"));
})();
