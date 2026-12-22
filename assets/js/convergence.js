/* Convergence: a fifth universe with its own photo-led layout.
   - The hero is one picture cut into layers (sky, inverted city, city, loose rocks) in assets/img/converge.
     The upper city sinks by itself over about a minute, and scrolling brings the two together.
   - Every section below is built from the text already in index.html, so there is one place to edit.
   The film-scale effects (storm, lightning, 3D rock, impact) are in cv-fx.js; this file decides when they happen.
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
let built=false,meet=null,end=null,evis=false,ctx=null,sky=null,rocks=null,W=0,H=0,dpr=1,wx=0,ww=0,wh=0,mob=false;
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
    <i data-fx hidden></i><div class="half a" aria-hidden="true"><img src="${DIR}skyline.webp" alt="" loading="lazy" decoding="async"></div>
    <div class="half b" aria-hidden="true"><img src="${DIR}skyline.webp" alt="" loading="lazy" decoding="async"></div>
    <p>Two aircraft, closing<br>on each other in midair.</p><div class="end"></div></div></section>
  <section class="cv-proj" id="cv-projects">${panels.map((p,i)=>i?scene(p):`<div class="wrap" style="padding-bottom:clamp(2rem,4vw,3.4rem)"><h2 class="cv-h rise">Projects</h2></div>`+scene(p)).join("")}</section>`;
  $("cvEnd").innerHTML=`
  <section class="cv-contact" id="cv-contact"><img src="${DIR}dusk.webp" alt="" loading="lazy" decoding="async"><i data-fx hidden></i><div class="wrap">
    <h2 class="cv-h rise">Let’s build something.</h2>
    <p class="rise">I’m looking for a Summer 2027 robotics or autonomy internship. LinkedIn is the fastest way to reach me.</p>
    <div class="cv-act rise"><a class="cv-btn on" href="https://www.linkedin.com/in/nathan-chong-378248346/" target="_blank" rel="noopener">LinkedIn</a><a class="cv-btn" href="https://github.com/hawaii-nc" target="_blank" rel="noopener">GitHub</a><a class="cv-btn" href="resume (3).pdf">Resume</a></div>
  </div></section>`;
  meet=$("cvMeet");end=$("cv-contact");seenE.observe(end);
  document.querySelectorAll("#cvTop .cv-h,#cvEnd .cv-h").forEach(split);
  document.querySelectorAll("#cvTop .rise,#cvTop .part,#cvEnd .rise").forEach(e=>seen.observe(e));
  seenM.observe(meet);
}
const seen=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){seen.unobserve(e.target);if(e.target.classList.contains("part"))assemble(e.target);else e.target.classList.add("in")}}),{threshold:.12,rootMargin:"0px 0px -6% 0px"});
const seenE=new IntersectionObserver(([e])=>{evis=e.isIntersecting;kick()});
const seenM=new IntersectionObserver(([e])=>{mvis=e.isIntersecting;kick()});
new IntersectionObserver(([e])=>{vis=e.isIntersecting;kick()}).observe(hero);

/* headings: each letter condenses out of the light */
function split(h){
  if(REDUCE)return;const s=h.textContent;h.setAttribute("aria-label",s);let i=0;
  h.innerHTML=s.split(" ").map(w=>`<span class="w" aria-hidden="true">${[...w].map(c=>`<i style="--i:${i++}">${c}</i>`).join("")}</span>`).join(" ");
}
/* photos: shards fly in from the direction of the impact and lock together, then the real image takes over */
function assemble(el){
  const ph=q(".cv-ph",el),im=q("img",ph);
  if(REDUCE||lite()||!im){el.classList.add("in");return}
  const run=()=>{
    const r=ph.getBoundingClientRect(),w=r.width,h=r.height;if(!w||!im.naturalWidth){el.classList.add("in");return}
    const c=document.createElement("canvas"),d=Math.min(1.5,devicePixelRatio||1),m=Math.min(160,w*.16);c.className="cv-shards";c.width=(w+2*m)*d;c.height=(h+2*m)*d;
    c.style.cssText=`left:${ph.offsetLeft-m}px;top:${ph.offsetTop-m}px;width:${w+2*m}px;height:${h+2*m}px`;el.appendChild(c);const g=c.getContext("2d");
    // same crop as object-fit: cover
    const s=Math.max(w/im.naturalWidth,h/im.naturalHeight),iw=im.naturalWidth*s,ih=im.naturalHeight*s,[ox,oy]=getComputedStyle(im).objectPosition.split(" ").map(v=>parseFloat(v)/100),ix=(w-iw)*ox,iy=(h-ih)*oy;
    const nx=Math.max(5,Math.round(w/88)),ny=Math.max(4,Math.round(h/88)),P=[];
    for(let y=0;y<=ny;y++)for(let x=0;x<=nx;x++)P.push([(x+(x&&x<nx?rnd(-.36,.36):0))*w/nx,(y+(y&&y<ny?rnd(-.36,.36):0))*h/ny]);
    const T=[],hx=w*rnd(.3,.7),hy=h*rnd(.35,.65),far=Math.hypot(w,h)*.6;
    for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){const a=y*(nx+1)+x,b=a+1,e=a+nx+1,f=e+1;for(const t3 of Math.random()<.5?[[a,b,e],[b,f,e]]:[[a,b,f],[a,f,e]]){
      const p=t3.map(i=>P[i]),cx=(p[0][0]+p[1][0]+p[2][0])/3,cy=(p[0][1]+p[1][1]+p[2][1])/3,L=Math.hypot(cx-hx,cy-hy)||1,z=rnd(.25,1);
      T.push({p,cx,cy,dx:(cx-hx)/L*z*m*2.2+rnd(-30,30),dy:(cy-hy)/L*z*m*1.8+rnd(-70,20),r:rnd(-2.4,2.4),sp:rnd(-4,4),s:rnd(.2,.9),de:L/far*.42+rnd(0,.16)})}}
    T.sort((a,b)=>b.de-a.de);let e=0,lt=0;const DUR=1.55;
    const step=now=>{
      if(lt)e+=Math.min(.05,(now-lt)/1000);lt=now;g.setTransform(d,0,0,d,m*d,m*d);g.clearRect(-m,-m,w+2*m,h+2*m);
      for(const s3 of T){const u=clamp((e/DUR-s3.de)/.44);if(u<=0)continue;const k=1-Math.pow(1-u,4),o=1-k;
        g.save();g.globalAlpha=Math.min(1,u*5);g.translate(s3.cx+s3.dx*o,s3.cy+s3.dy*o);g.rotate(s3.r*o);const f=Math.cos(s3.sp*o);g.scale((1+s3.s*o)*(Math.abs(f)<.06?.06:f),1+s3.s*o);g.translate(-s3.cx,-s3.cy);
        g.beginPath();s3.p.forEach((p,i)=>i?g.lineTo(p[0]+(p[0]-s3.cx)*.012,p[1]+(p[1]-s3.cy)*.012):g.moveTo(p[0],p[1]));g.closePath();
        g.save();g.clip();g.drawImage(im,ix,iy,iw,ih);if(o>.01){g.globalCompositeOperation="multiply";g.fillStyle=`rgba(20,24,32,${(o*.75).toFixed(2)})`;g.fill()}g.restore();
        const hot=u<1?Math.sin(u*3.1416):0;if(hot>.02){g.globalCompositeOperation="lighter";g.strokeStyle=`rgba(255,190,115,${(hot*.75).toFixed(2)})`;g.lineWidth=1.1;g.stroke()}g.restore()}
      if(e<DUR*1.06)requestAnimationFrame(step);else{el.classList.add("in","set");c.remove()}
    };requestAnimationFrame(step);
  };
  im.complete&&im.naturalWidth?run():(im.addEventListener("load",run,{once:true}),im.addEventListener("error",()=>el.classList.add("in"),{once:true}));
}
/* embers drifting over the whole page between the big scenes; scrolling drags them into streaks */
const air=document.createElement("canvas");air.className="cv cv-air";air.setAttribute("aria-hidden","true");document.body.appendChild(air);
let ag=null,ash=[],ly=0,vy=0;
function embers(dt){
  if(REDUCE||lite()){if(ag)ag.clearRect(0,0,air.width,air.height);return}
  const w=innerWidth,h=innerHeight;if(air.width!==w||air.height!==h){air.width=w;air.height=h}
  ag=ag||air.getContext("2d");const n=w<700?22:46;while(ash.length<n)ash.push({x:Math.random(),y:Math.random(),z:rnd(.25,1),p:rnd(0,6.3),v:rnd(.012,.035)});ash.length=n;
  vy+=((scrollY-ly)-vy)*.25;ly=scrollY;const big=fxOn&&(vis||mvis||evis)?.25:1;ag.clearRect(0,0,w,h);ag.globalCompositeOperation="lighter";ag.lineCap="round";
  for(const a of ash){a.y-=a.v*a.z*dt*1.6+vy*a.z*.45/h;a.x+=Math.sin(t*.5+a.p)*.0004*a.z;a.y=(a.y%1+1)%1;a.x=(a.x%1+1)%1;
    const l=clamp(Math.abs(vy)*a.z*.7,0,70),al=(.22+.3*Math.sin(t*(1.5+a.z*2)+a.p))*a.z*big;if(al<=.01)continue;
    ag.strokeStyle=`rgba(255,${150+a.z*60|0},${80+a.z*50|0},${al.toFixed(3)})`;ag.lineWidth=.8+a.z*1.7;ag.beginPath();ag.moveTo(a.x*w,a.y*h);ag.lineTo(a.x*w+.1,a.y*h+Math.sign(vy)*l+.1);ag.stroke()}
}
/* lightning: one strike at a time, seconds apart, each a soft double pulse (never a strobe) */
const bolt={x0:.5,x1:.5,seed:1,at:2.2,e:9};
function storm(dt,k){
  bolt.e+=dt;if(t>bolt.at){bolt.at=t+rnd(3.6,7)*(1-k*.35);bolt.e=0;bolt.seed=rnd(1,90);bolt.x0=rnd(.24,.78);bolt.x1=bolt.x0+rnd(-.07,.07)}
  const e=bolt.e;return Math.min(1,e*14)*(Math.exp(-e*7)+.55*Math.exp(-Math.pow((e-.34)*9,2)))*(e<1.4?1:0);
}
let fxOn=false,imp=0,impOn=false,imm=0,immOn=false;
document.addEventListener("cvfx",()=>{fxSync();if(on()){if(!fxOn)initSky();resize();kick()}});
// Lite mode can be switched at any moment: hand over between the effects canvas and the layered images
function fxSync(){fxOn=!!window.cvFX&&cvFX.state==="ok"&&!lite();root.classList.toggle("cv-gl",fxOn);if(!fxOn){document.querySelectorAll(".cv-meet .gl,.cv-contact.gl").forEach(e=>e.classList.remove("gl"));document.querySelector("canvas.cv-fx")?.remove()}}
document.addEventListener("litechange",()=>{if(on()){fxSync();start()}});
const res=()=>Math.min(mob?1.25:1.3,devicePixelRatio||1)*(window.ncPerf?ncPerf.res("hero"):1),rays=()=>[16,11,7][window.ncPerf?ncPerf.tier:0];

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
    const p=REDUCE?0:prog(hero),k=REDUCE?.3:clamp((1-Math.exp(-t/26))*.34*(1-p)+sm(0,.6,p));
    const ty=-.055*(1-Math.min(1,k/.4))*1.5,su=1+Math.max(0,k-.12)*.56,sl=1+k*.2,bob=REDUCE?0:Math.sin(t*.35)*.0016;
    px+=((mx*-14)-px)*Math.min(1,dt*3);
    world.style.setProperty("--fx",px.toFixed(1)+"px");
    // each layer's own height is a fraction of the picture, so percentages are scaled back up; y shift happens before the scale
    up.style.transform=`scale(${su.toFixed(4)}) translate3d(${(px*.5).toFixed(1)}px,${((ty+bob)*150).toFixed(3)}%,0)`;
    low.style.transform=`scale(${sl.toFixed(4)})`;
    const w=Math.round(125-63*sm(.1,.95,k));if(w!==lastW){lastW=w;title.style.setProperty("--w",w+"%")}
    title.style.opacity=1-sm(.4,.54,p);lead.style.opacity=1-sm(.12,.34,p);lead.style.pointerEvents=p>.3?"none":"";
    glow.style.opacity=(fxOn?0:.12*k+.88*sm(.45,.66,p)).toFixed(3);dark.style.opacity=(fxOn?sm(.7,1,p)*.55:sm(.62,.82,p)).toFixed(3);
    if(fxOn){
      // the impact fires once when the cities meet, and rearms if you scroll back up
      if(p>.5&&!impOn){impOn=true;imp=.001}else if(p<.42)impOn=false;if(imp>0){imp+=dt/1.7;if(imp>=1)imp=0}
      const L=storm(dt,k),q3=k*k*.0032+(imp?Math.exp(-imp*5)*.02:0),seam=.605,cr=[((wx+px+ww*.5)/W*2-1)*W/H,1-2*seam*wh/H];
      if(p<.97||imp)cvFX.host(stage),cvFX.draw(0,{W,H,dpr:res(),t,k,shock:imp,cam:Math.sin(t*.11)*.5-px/14*.9,lit:L,rays:rays(),world:[wx+px,0,ww,wh],up:[su,ty+bob,sl,seam],
        bolt:[bolt.x0,bolt.x1,bolt.seed,L],shake:[(Math.sin(t*31)+Math.sin(t*47.3))*q3*.5,(Math.sin(t*37.7)+Math.cos(t*53.1))*q3*.5],ctr:[clamp(cr[0]/(W/H),-1,1),cr[1]],rocks:mob?.5:1,amt:mob?.8:1});
    }else{if(sky)sky(t);if(ctx)debris(dt,k,su,ty,1-sm(.6,.8,p))}
  }
  if(mvis&&meet){
    const p=REDUCE?.45:prog(meet),k=sm(0,.6,p);
    meet.style.setProperty("--ty",(-46+k*51).toFixed(2)+"%");meet.style.setProperty("--w",Math.round(120-58*k)+"%");
    meet.style.setProperty("--o",(1-sm(.4,.6,p)).toFixed(3));meet.style.setProperty("--e",(fxOn?sm(.74,1,p)*.62:sm(.66,.86,p)*.94).toFixed(3));
    if(fxOn){cvFX.need(1);const pin=meet.firstElementChild;if(p>.56&&!immOn){immOn=true;imm=.001}else if(p<.48)immOn=false;if(imm>0){imm+=dt/1.7;if(imm>=1)imm=0}
      if(cvFX.r1&&!(vis&&prog(hero)<.97)){const w=pin.clientWidth,h=pin.clientHeight,hh=Math.max(w*.41,innerHeight*.56),s=Math.max(w/2000,hh/820),iw=2000*s,L=storm(dt,k),q3=k*k*.0022+(imm?Math.exp(-imm*5)*.017:0);
        cvFX.host(pin);pin.classList.add("gl");cvFX.draw(1,{W:w,H:h,dpr:res(),t,k,shock:imm,lit:L,pic:[(w-iw)*.56,h/2-(-46+k*51)/100*hh,iw,820*s],bolt:[bolt.x0,bolt.x1,bolt.seed,L],
          shake:[Math.sin(t*41)*q3,Math.sin(t*33.3)*q3],ctr:[((w-iw)*.56+.5597*iw)/w*2-1,0],rocks:mob?.3:.6,amt:.8})}}
  }
  if(evis&&end&&fxOn&&!mvis){cvFX.need(2);
    if(cvFX.r2){const r=end.getBoundingClientRect(),w=r.width,h=r.height,a=REDUCE?1:sm(0,1,1-clamp(r.top/innerHeight)),s=Math.max(w/1800,h/1260),iw=1800*s,ih=1260*s,L=storm(dt,.5),W0=Math.max(w,h*1.5),H0=W0*.5625;
      cvFX.host(end);end.classList.add("gl");cvFX.draw(2,{W:w,H:h,dpr:res(),t,k:.35+.3*a,lit:L,cam:Math.sin(t*.1)*.6,pic:[(w-iw)*.62,h-ih,iw,ih],world:[(w-W0)*(mob?.36:.5),0,W0,H0],up:[1.02+.06*a+Math.sin(t*.13)*.012,-.36+.2*a+Math.sin(t*.3)*.003,1,.6],
        bolt:[bolt.x0,bolt.x1,bolt.seed,L],shake:[Math.sin(t*29)*.0006,Math.sin(t*35)*.0006],rocks:mob?.3:.55,amt:.75})}}
  embers(dt);
  root.classList.toggle("cv-past",scrollY>hero.offsetHeight-90);
}
function loop(now){
  raf=0;if(!on()||document.hidden)return;
  if(now-last>=(window.ncPerf?ncPerf.minDt("hero"):16)){const dt=Math.min(.05,(now-last)/1000);last=now;t+=dt;paint(dt)}
  if(!REDUCE)raf=requestAnimationFrame(loop);
}
function kick(){if(!on())return;if(REDUCE){paint(0);return}if(!raf){last=performance.now()-20;raf=requestAnimationFrame(loop)}}
function start(){
  if(!on()){root.classList.remove("cv-past");return}
  hero.querySelectorAll("img[data-src]").forEach(i=>{i.src=i.dataset.src;i.removeAttribute("data-src")});
  build();ctx=ctx||cvs.getContext("2d");
  if(!rocks&&!REDUCE){const i=new Image();i.onload=()=>rocks=i;i.src=DIR+"rocks.webp"}
  if(!REDUCE&&!lite()&&window.cvFX&&cvFX.state==="idle")cvFX.load();
  if(!window.cvFX||cvFX.state==="fail")initSky();resize();paint(0);kick();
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
