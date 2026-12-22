/* The Convergence tracker's globe: a real Earth, ray-traced on the GPU in one full-screen pass.
   NASA Blue Marble by day, Black Marble city lights on the dark side, drifting clouds with shadows, sun glint on water,
   and an atmosphere. The US and Hawaii have their own sharper tiles for close zooms.
   index.html owns the camera, pins and input; it calls ncGlobe.draw() with the same view numbers and places pins with
   ncGlobe.project(). Without WebGL2 (or if an image fails) ncGlobe.state becomes "fail" and the flat map is drawn instead. */
(function(){
"use strict";
const cvs=document.getElementById("globe");if(!cvs)return;
const D=3.4,DIR="assets/img/converge/",RAD=Math.PI/180;
const G=window.ncGlobe={state:"idle",draw(){},
  // world degrees (tracker units: x = lon+180, y = 84-lat) to stage pixels, plus how far round the horizon the point is
  project(x,y,v,cx,cy){
    const f=v.s/RAD*(D-1),l=(x-v.x)*RAD,p=(84-y)*RAD,q=(84-v.y)*RAD,cp=Math.cos(p),sp=Math.sin(p),cq=Math.cos(q),sq=Math.sin(q);
    const X=cp*Math.sin(l),Y=sp*cq-cp*Math.cos(l)*sq,Z=sp*sq+cp*Math.cos(l)*cq,k=f/(D-Z);
    return[cx+X*k,cy-Y*k,Z-1/D];
  },
  limb:s=>s/RAD*(D-1)/Math.sqrt(D*D-1), // on-screen radius of the globe at scale s
  load};
const set=s=>{G.state=s;document.dispatchEvent(new Event("globechange"))};
const VS=`#version 300 es
in vec2 p;void main(){gl_Position=vec4(p,0.,1.);}`;
const FS=`#version 300 es
precision highp float;
uniform vec2 c;uniform float f,px,t;uniform vec2 ll;uniform float zoom;
uniform sampler2D day,aux,us,hi;out vec4 o;
const float D=${D.toFixed(2)},PI=3.14159265;
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec3 earth(vec3 n){float a=ll.y,y=n.y*cos(a)+n.z*sin(a),z=-n.y*sin(a)+n.z*cos(a);return vec3(n.x,y,z);}
vec2 uvOf(vec3 e){return vec2(fract((atan(e.x,e.z)+ll.x)/(2.*PI)),acos(clamp(e.y,-1.,1.))/PI);}
vec3 lin(vec3 v){return v*v;}
void main(){
  vec2 q=vec2(gl_FragCoord.x-c.x,gl_FragCoord.y-c.y);
  vec3 rd=normalize(vec3(q,-f)),ro=vec3(0.,0.,D);
  float b=dot(ro,rd),h2=D*D-b*b,h=sqrt(h2); // h = how close the ray passes to the centre
  vec3 sun=normalize(vec3(-.62,.5,.72));
  vec3 col=vec3(.0035,.005,.008);
  // a few faint stars
  vec2 g=floor(gl_FragCoord.xy/(px*3.)),r=fract(gl_FragCoord.xy/(px*3.))-.5;float s=hash(g);
  col+=vec3(.9,.95,1.)*step(.9965,s)*smoothstep(.34,0.,length(r))*.35*fract(s*917.);
  // atmosphere outside the disc
  vec3 mid=normalize(ro+rd*(-b));float day0=smoothstep(-.45,.75,dot(mid,sun));
  vec3 air=mix(vec3(.75,.33,.14),vec3(.22,.48,1.),smoothstep(-.1,.45,dot(mid,sun)));
  float halo=exp(-max(h-1.,0.)*34.)*.62+exp(-max(h-1.,0.)*9.)*.1;
  col+=air*halo*day0;
  float edge=clamp((1.-h)*f/sqrt(D*D-1.)/1.2+.5,0.,1.);
  if(edge>0.){
    float d=-b-sqrt(max(0.,1.-h2));vec3 n=normalize(ro+rd*d),e=earth(n);
    vec2 uv=uvOf(e);
    // derivatives without the seam at the date line
    vec2 u2=vec2(fract(uv.x+.5),uv.y),dx=dFdx(uv),dy=dFdy(uv),ex=dFdx(u2),ey=dFdy(u2);
    if(abs(ex.x)<abs(dx.x))dx=ex;if(abs(ey.x)<abs(dy.x))dy=ey;
    vec3 k=textureGrad(day,uv,dx,dy).rgb;vec4 ax=textureGrad(aux,uv,dx,dy);
    vec2 deg=vec2(uv.x*360.-180.,90.-uv.y*180.);
    vec2 a=vec2((deg.x+128.)/64.,(52.-deg.y)/30.),m=min(a,1.-a);float w=smoothstep(0.,.05,min(m.x,m.y));
    if(w>0.)k=mix(k,textureGrad(us,a,dx*vec2(360./64.,6.),dy*vec2(360./64.,6.)).rgb,w);
    a=vec2((deg.x+162.)/9.,(24.-deg.y)/7.);m=min(a,1.-a);w=smoothstep(0.,.12,min(m.x,m.y));
    if(w>0.)k=mix(k,textureGrad(hi,a,dx*vec2(40.,180./7.),dy*vec2(40.,180./7.)).rgb,w);
    k=lin(k);
    float nl=dot(n,sun),lit=smoothstep(-.12,.62,nl),water=ax.b;
    k=mix(k,k*vec3(.62,.78,.95),water*.35);
    k=mix(vec3(dot(k,vec3(.3,.6,.1))),k,.86)*2.5;
    float cz=1.-smoothstep(.35,1.,zoom);
    vec2 cu=vec2(fract(uv.x+t*.00022),uv.y);
    float cl=textureGrad(aux,cu,dx,dy).g,cs=textureGrad(aux,cu+vec2(.0022,.0026),dx,dy).g;
    cl=smoothstep(.12,.95,cl)*.86*cz;cs=smoothstep(.12,.95,cs)*.5*cz;
    vec3 sh=k*(1.-cs)*(lit*1.15+.012);
    vec3 hv=normalize(sun-rd);float sp=pow(max(dot(n,hv),0.),70.);
    sh+=vec3(1.,.86,.66)*sp*water*(1.-cl)*.34*lit*(1.-zoom);
    sh=mix(sh,vec3(.92,.94,.97)*(lit*.95+.015),cl);
    // warm band where day turns to night, then the city lights
    sh*=mix(vec3(1.),vec3(1.25,.82,.58),smoothstep(.42,.02,nl)*smoothstep(-.2,.05,nl));
    sh+=vec3(1.,.68,.34)*ax.r*ax.r*1.5*(1.-smoothstep(-.12,.2,nl))*(1.-cl*.7);
    float fr=pow(1.-max(dot(n,-rd),0.),3.2);
    sh+=mix(vec3(.8,.36,.16),vec3(.25,.5,1.),smoothstep(-.05,.4,nl))*fr*lit*.75*(1.-zoom*.6);
    col=mix(col,sh,edge);
  }
  col=1.-exp(-col*1.25);
  o=vec4(sqrt(col)+(hash(gl_FragCoord.xy+fract(t))-.5)/255.,1.);
}`;
function load(){
  if(G.state!=="idle")return;set("loading");
  const g=cvs.getContext("webgl2",{alpha:false,antialias:false,depth:false,powerPreference:"high-performance"});if(!g){set("fail");return}
  const max=g.getParameter(g.MAX_TEXTURE_SIZE);
  const sh=(k,s)=>{const o=g.createShader(k);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))console.warn(g.getShaderInfoLog(o));return o};
  const pr=g.createProgram();g.attachShader(pr,sh(g.VERTEX_SHADER,VS));g.attachShader(pr,sh(g.FRAGMENT_SHADER,FS));g.linkProgram(pr);
  if(!g.getProgramParameter(pr,g.LINK_STATUS)||max<4096){set("fail");return}
  const U=Object.fromEntries(["c","f","px","t","ll","zoom","day","aux","us","hi"].map(n=>[n,g.getUniformLocation(pr,n)]));
  g.useProgram(pr);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);
  const l=g.getAttribLocation(pr,"p");g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
  const an=g.getExtension("EXT_texture_filter_anisotropic");
  const tex=(unit,name,src,wrap)=>new Promise((ok,no)=>{const im=new Image();im.decoding="async";im.onerror=no;im.onload=()=>{try{
    g.activeTexture(g.TEXTURE0+unit);g.bindTexture(g.TEXTURE_2D,g.createTexture());g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);g.generateMipmap(g.TEXTURE_2D);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,wrap?g.REPEAT:g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
    if(an)g.texParameterf(g.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(8,g.getParameter(an.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    g.uniform1i(U[name],unit);ok()}catch(e){no(e)}};im.src=DIR+src});
  cvs.addEventListener("webglcontextlost",()=>set("fail"));
  G.draw=(v,W,H,cx,cy,dpr,t)=>{
    const w=Math.round(W*dpr),h=Math.round(H*dpr);if(cvs.width!==w||cvs.height!==h){cvs.width=w;cvs.height=h}
    g.viewport(0,0,w,h);g.uniform2f(U.c,cx*dpr,h-cy*dpr);g.uniform1f(U.f,v.s/RAD*(D-1)*dpr);g.uniform1f(U.px,dpr);g.uniform1f(U.t,t);
    g.uniform2f(U.ll,v.x*RAD,(84-v.y)*RAD);g.uniform1f(U.zoom,Math.max(0,Math.min(1,Math.log(v.s/7)/Math.log(4))));g.drawArrays(g.TRIANGLES,0,3);
  };
  Promise.all([tex(0,"day","earth.webp",1),tex(1,"aux","earth-aux.webp",1),tex(2,"us","earth-us.webp"),tex(3,"hi","earth-hi.webp")]).then(()=>set("ok"),()=>set("fail"));
}
// fetch the imagery only in this universe, shortly before the globe scrolls into view
let near=false;const go=()=>{if(near&&document.documentElement.dataset.skin==="converge")load()};
new IntersectionObserver(([e])=>{near=e.isIntersecting;go()},{rootMargin:"1200px"}).observe(document.getElementById("stage"));
document.addEventListener("skinchange",()=>setTimeout(go,100));
})();
