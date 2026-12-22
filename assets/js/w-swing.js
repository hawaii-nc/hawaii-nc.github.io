/* Rebound: late morning over Sixth Avenue. A small test pilot called Cheeks has had his heart broken and is swinging about it.
   - The hero film (121 rendered frames) runs from a cornice at W 53 St, down over the traffic at W 56 St, and out above Central Park.
   - The route inset draws his real flight path, street against height, and fills in as the page scrolls.
   - The same orange line becomes the work history below, then turns the corner so that he can hang from it.
   Every word about Nathan comes from index.html through the engine; only the captions about Cheeks are written here. */
(function(){
"use strict";
const DIR="assets/img/swing/";
/* flight path every third frame: metres along the avenue, metres above it */
const PATH=[[0,154],[0,154],[0,154],[0,154],[0,154],[0,154],[0,154],[0,154],[1,154],[2,152],[7,148],[17,144],[31,138],[47,114],[67,91],[95,66],[127,45],[158,30],[190,20],[220,15],[249,14],[278,15],[308,20],[338,30],[368,43],[396,61],[421,81],[442,103],[461,125],[478,145],[493,161],[507,175],[518,186],[528,195],[535,201],[540,205],[543,206],[545,206],[546,206],[546,207],[547,207]];
const STREETS=[[16,"53"],[95,"54"],[175,"55"],[254,"56"],[340,"57"],[425,"58"],[511,"59"]],TOP=226,Y=h=>TOP-h;
const LEN=[0];for(let i=1;i<PATH.length;i++)LEN[i]=LEN[i-1]+Math.hypot(PATH[i][0]-PATH[i-1][0],PATH[i][1]-PATH[i-1][1]);
const D="M"+PATH.map(p=>`${p[0]} ${Y(p[1])}`).join("L"),ALL=LEN[LEN.length-1];
let map=null;

const hero=d=>`<div class="sw-title"><div class="wrap"><h1><span>${d.name[0]}</span> <span>${d.name[1]}</span></h1>
  <p>Robots, drones, and the embedded software that keeps them from crashing.</p>
  <div class="wd-act"><a class="wd-btn on" href="#projects">See my projects</a><a class="wd-btn" href="${d.resume}">Resume</a></div></div></div>
  <div class="sw-map" aria-hidden="true"><svg viewBox="-12 0 584 262" fill="none">
    <path class="gd" d="M0 ${TOP}H560"/>${STREETS.map(s=>`<path class="gd" d="M${s[0]} ${TOP-5}v10"/><text x="${s[0]}" y="${TOP+28}">${s[1]}</text>`).join("")}
    <path class="rt" d="${D}"/><path class="fl" d="${D}" stroke-dasharray="${ALL}" stroke-dashoffset="${ALL}"/><circle r="10" cx="0" cy="${Y(154)}"/></svg><p><b>6 Av at W 53 St</b> <span>154 m up</span></p></div>`;

const row=j=>{const T=j.id?"button":j.open?"a":"div",go=j.id?"Read the project":j.open?"Get in touch":"";
  return`<li class="rise${j.open?" next":""}"><${T} class="sw-stop"${j.id?` type="button" data-open="${j.id}"`:j.open?' href="#contact"':""}><span class="when">${j.when}</span><span class="name"><b>${j.name}</b><span>${j.role}</span></span><span class="line">${j.line}${go?`<span class="go">${go}</span>`:""}</span></${T}></li>`};
const block=p=>`<article class="sw-block b-${p.id} rise"><div class="ph"><img src="${p.img}" alt="" loading="lazy" decoding="async"></div><div class="tx"><div class="hd"><h3>${p.title}</h3><p class="org">${p.org}<br>${p.role}, ${p.dates}</p></div>
  <div class="bd"><p>${p.text}</p><p class="tags">${p.tags.join(", ")}</p><button class="wd-btn" type="button" data-open="${p.id}" aria-label="Read the full project: ${p.title}">Read the full project</button></div></div></article>`;
const street=(n,c)=>`<p class="st ${c||""}" aria-hidden="true"><span>${n}</span></p>`;

function top(d){
  const P=Object.fromEntries(d.projects.map(p=>[p.id,p])),b=id=>P[id]?block(P[id]):"";
  return`<section class="sw-intro"><div class="wrap">
    <div class="tx"><p class="big rise">${d.lede}</p><ul class="rise">${d.facts.map(f=>`<li>${f}</li>`).join("")}</ul></div>
    <figure class="rise"><img src="${d.photo}" alt="${d.photoAlt}" width="760" height="955" loading="lazy" decoding="async"><figcaption>${d.photoCap}</figcaption></figure>
  </div></section>
  <section class="sw-work" id="w-work">
    <figure class="sw-sit"><img src="${DIR}sit.webp" alt="Cheeks, a small golden hamster in an orange flight suit, sitting on the edge with his drone hovering beside him" loading="lazy" decoding="async"><figcaption>Cheeks, test pilot. Currently not talking about it.</figcaption></figure>
    <div class="wrap"><h2 class="wd-h rise">Work</h2><ol class="sw-line">${d.jobs.map(row).join("")}</ol></div>
  </section>
  <section class="sw-proj" id="w-projects">
    <div class="sw-hang"><img src="${DIR}hang.webp" alt="Cheeks hanging from his grapple cable, looking down" loading="lazy" decoding="async"></div>
    <div class="wrap"><div class="sw-head"><h2 class="wd-h rise">Projects</h2><p class="rise">Cable rated to 40&nbsp;kg. Cheeks weighs 140&nbsp;g, before feelings.</p></div>
    <div class="sw-grid">${b("raar")}${street("W 54 St")}${b("rma")}${b("petal")}${street("W 55 St")}${b("urc")}<div class="col">${b("kokua")}${b("anteres")}</div>${d.projects.filter(p=>!/^(raar|rma|petal|urc|kokua|anteres)$/.test(p.id)).map(block).join("")}</div></div>
  </section>`;
}
const tail=d=>`<section class="sw-contact" id="w-contact"><picture><source media="(max-aspect-ratio:4/5)" srcset="${DIR}phone-p.webp"><img class="bg" src="${DIR}phone.webp" alt="Cheeks sitting on a cornice above the city, looking at his phone" loading="lazy" decoding="async"></picture>
  <div class="wrap"><h2 class="wd-h rise">Let’s build something.</h2>
  <p class="rise">I’m looking for a Summer 2027 robotics or autonomy internship. LinkedIn is the fastest way to reach me.</p>
  <div class="wd-act rise"><a class="wd-btn on" href="${d.linkedin}" target="_blank" rel="noopener">LinkedIn</a><a class="wd-btn" href="${d.github}" target="_blank" rel="noopener">GitHub</a><a class="wd-btn" href="${d.resume}">Resume</a></div></div>
  <p class="cap">Last seen 14 minutes ago. Not that he checked.</p></section>`;

function paint(s){
  if(!map||!map.isConnected){const e=document.querySelector(".sw-map");if(!e)return;map=e;map.f=e.querySelector(".fl");map.c=e.querySelector("circle");map.b=e.querySelector("b");map.s=e.querySelector("span")}
  if(s.at===undefined)return;
  const x=s.clamp(s.at)*(PATH.length-1),i=Math.min(PATH.length-2,x|0),k=x-i,a=PATH[i],b=PATH[i+1],m=a[0]+(b[0]-a[0])*k,h=a[1]+(b[1]-a[1])*k;
  map.f.setAttribute("stroke-dashoffset",(ALL-(LEN[i]+(LEN[i+1]-LEN[i])*k)).toFixed(1));map.c.setAttribute("cx",m.toFixed(1));map.c.setAttribute("cy",Y(h).toFixed(1));
  let n=STREETS[0];for(const t of STREETS)if(Math.abs(t[0]-m)<Math.abs(n[0]-m))n=t;
  const w=n[1]==="59"?"Central Park South":`6 Av at W ${n[1]} St`,u=`${Math.round(h)} m up`;if(map.b.textContent!==w)map.b.textContent=w;if(map.s.textContent!==u)map.s.textContent=u;
}

ncWorld({id:"swing",film:{frames:121,blendMax:1},still:0,vh:560,end:.84,drift:.05,
  labels:{work:"Work",projects:"Projects",map:"Map",contact:"Contact",where:"Where I’ve been",foot:"Made somewhere in the Mojave. She said she needed space. He works in aerospace, so this was confusing."},
  hero,top,tail,paint});
})();
