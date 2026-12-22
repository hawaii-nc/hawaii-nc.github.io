/* Convergence scene renderer (WebGL2): one New York, and the same New York flipped above it, sharing one sky.
   Two real photographs with the sky removed (assets/img/converge). The shader paints the sky between them, lights each
   world a little differently, adds distance haze, and turns the window lights on outward from the point where the spires meet.
   convergence.js owns timing and calls draw(). If anything fails, state is "fail" and the plain images underneath stay. */
(function(){
"use strict";
const DIR="assets/img/converge/",F=window.cvFX={state:"idle",ready:{},draw(){},load(){},need(){},host(){}};
const VS=`#version 300 es
in vec2 p;void main(){gl_Position=vec4(p,0.,1.);}`;
const FS=`#version 300 es
precision highp float;
uniform vec2 R;uniform float t,k,rip,touch,px,depth;
uniform vec4 pic;        // lower city: left, top, width in pixels, height as a fraction of width
uniform vec3 geo;        // spire x, spire y, horizon y, as fractions of the picture's width
uniform vec3 c0,c1,c2,c3,c4,tl,tu; // sky from the lower horizon to the upper one, then the light on each city
uniform sampler2D city,lamp;out vec4 o;
float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return s;}
vec3 L(vec3 c){return pow(c,vec3(2.2));}
vec3 sky(float s,vec2 q){
  s=clamp(s,0.,1.);vec3 a=L(c0),b=L(c1),c=L(c2),d=L(c3),e=L(c4);
  vec3 v=mix(a,b,smoothstep(0.,.27,s));v=mix(v,c,smoothstep(.16,.54,s));v=mix(v,d,smoothstep(.44,.82,s));v=mix(v,e,smoothstep(.72,1.,s));
  // long, soft streaks of high cloud, barely moving
  float f=fbm(vec2(q.x*1.5+t*.006,q.y*8.+fbm(vec2(q.x*2.2-t*.004,q.y*3.))*1.6));
  v*=1.+.34*(smoothstep(.36,.74,f)-.4)*smoothstep(0.,.2,s)*smoothstep(1.,.8,s);
  return v;
}
// one city, straight photo coordinates: v is pixels down from the top of its picture
vec4 town(vec2 f,vec3 tint,vec3 hz,out float glow){
  vec2 u=vec2((f.x-pic.x)/pic.z,(f.y-pic.y)/pic.z);
  float dp=smoothstep(geo.z,pic.w,u.y);u.x+=depth*(dp*.011-.0015);u.x=(u.x-geo.x)*(1.-.045*k*dp)+geo.x; // nearer streets move more
  vec2 w=vec2(u.x,u.y/pic.w);glow=0.;if(w.y<0.)return vec4(0);w.y=min(w.y,.999);
  vec4 c=texture(city,w);vec3 a=c.a>.002?L(c.rgb/c.a):vec3(0);
  vec4 lp=texture(lamp,w);a*=tint;a=mix(vec3(dot(a,vec3(.25,.6,.15))),a,.9);
  a=mix(a,hz*.9,lp.g*.62);                                          // distance haze, painted per building (green channel)
  glow=lp.r+.55*textureLod(lamp,w,2.6).r+.8*textureLod(lamp,w,4.4).r;glow*=1.-.5*lp.g;
  return vec4(a,c.a);
}
vec3 film(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){
  vec2 f=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y),m=vec2(f.x,R.y-f.y),q=f/R.y;
  float yl=pic.y+geo.z*pic.z,s=(yl-f.y)/(2.*yl-R.y);                // 0 at the lower horizon, 1 at the upper
  vec3 col=sky(s,q),A=L(c0),B=L(c4);
  vec2 T=vec2(pic.x+geo.x*pic.z,R.y*.5);float r=length((f-T)/R.y);
  float on=smoothstep(.0,.22,rip*1.75-r);                            // lights spreading from the touch
  col*=1.-.38*k*(1.-.3*touch*exp(-r*2.5));A*=1.-.38*k;B*=1.-.38*k; // evening falls as they close
  float g1,g2;vec4 lo=town(f,tl,A,g1),hi=town(m,tu,B,g2);
  vec3 lampL=vec3(1.,.60,.26),lampU=vec3(1.,.70,.42);
  float tw=.9+.1*sin(t*.7+h2(floor(f/(px*9.)))*40.);
  // the glow of each city in the air above it
  col+=A*.18*on*exp(-abs(f.y-yl)/R.y*7.)+B*.12*on*exp(-abs(m.y-yl)/R.y*7.);
  float seam=exp(-pow(r*3.1,2.))*touch;col+=L(vec3(1.,.78,.62))*seam*.12;
  lo.rgb*=1.-.36*k;hi.rgb*=1.-.36*k;
  lo.rgb+=lampL*(g1*g1*1.6+g1*.25)*(.05+1.5*on)*tw;hi.rgb+=lampU*(g2*g2*1.6+g2*.25)*(.05+1.4*on)*tw;
  lo.rgb+=lo.rgb*L(vec3(1.,.8,.65))*seam*1.6;hi.rgb+=hi.rgb*L(vec3(1.,.8,.65))*seam*1.6;
  col=mix(col,hi.rgb,hi.a);col=mix(col,lo.rgb,lo.a);
  // where the spires touch: a small, steady light
  col+=L(vec3(1.,.9,.78))*touch*(exp(-r*r*42000.)*2.+exp(-r*75.)*.3+exp(-r*12.)*.07);
  vec2 v=f/R-.5;col*=1.-dot(v,v)*.55;col=film(col*1.05);
  o=vec4(pow(col,vec3(1./2.2))+(h2(gl_FragCoord.xy+fract(t*3.)*97.)-.5)*.012,1.); // dither keeps the sky free of bands
}`;
const S={
  midtown:{fit:1.03,geo:[.4809,.0125,.1412],asp:.4531,c:[[.93,.58,.43],[.78,.52,.50],[.50,.43,.53],[.32,.39,.54],[.42,.51,.65]],l:[1.12,.86,.74],u:[.70,.86,1.14]},
  downtown:{fit:.86,geo:[.3878,.0116,.3550],asp:.4978,c:[[.62,.45,.52],[.44,.38,.49],[.23,.28,.41],[.19,.29,.42],[.34,.46,.55]],l:[.95,.70,.66],u:[.70,.78,.84]}
};
F.scenes=S;
F.load=()=>{
  if(F.state!=="idle")return;F.state="loading";const cvs=document.createElement("canvas");cvs.className="cv-fx";cvs.setAttribute("aria-hidden","true");
  const fail=m=>{if(m)console.warn("cv-fx",m);F.state="fail";cvs.remove();document.dispatchEvent(new Event("cvfx"))};
  const g=cvs.getContext("webgl2",{alpha:false,antialias:false,depth:false,powerPreference:"high-performance"});if(!g)return fail();
  const p=g.createProgram();for(const[k,s]of[[g.VERTEX_SHADER,VS],[g.FRAGMENT_SHADER,FS]]){const o=g.createShader(k);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))return fail(g.getShaderInfoLog(o));g.attachShader(p,o)}
  g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))return fail(g.getProgramInfoLog(p));g.useProgram(p);
  const u=n=>u[n]===undefined?u[n]=g.getUniformLocation(p,n):u[n];
  g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);
  const l=g.getAttribLocation(p,"p");g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
  const an=g.getExtension("EXT_texture_filter_anisotropic"),T={},asked={};
  const tex=src=>new Promise((ok,no)=>{const im=new Image();im.decoding="async";im.onerror=()=>no(src);im.onload=()=>{try{
    const x=g.createTexture();g.activeTexture(g.TEXTURE2);g.bindTexture(g.TEXTURE_2D,x);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
    g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);g.generateMipmap(g.TEXTURE_2D);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.MIRRORED_REPEAT);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);if(an)g.texParameterf(g.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,4);ok(x)}catch(e){no(e)}};im.src=DIR+src});
  F.need=n=>{if(asked[n])return Promise.resolve();asked[n]=1;const sm=innerWidth*Math.min(2,devicePixelRatio||1)<1300||g.getParameter(g.MAX_TEXTURE_SIZE)<4096;
    return Promise.all([tex(n+(sm?"-sm":"")+".webp"),tex(n+"-lights.webp")]).then(x=>{T[n]=x;F.ready[n]=true})};
  F.host=h=>{if(cvs.parentNode!==h)h.insertBefore(cvs,h.querySelector("[data-fx]"))};
  cvs.addEventListener("webglcontextlost",e=>{e.preventDefault();fail("context lost")});
  g.uniform1i(u("city"),0);g.uniform1i(u("lamp"),1);
  F.draw=(n,o)=>{
    const s=S[n],d=o.dpr,w=Math.round(o.W*d),h=Math.round(o.H*d);if(cvs.width!==w||cvs.height!==h){cvs.width=w;cvs.height=h}
    g.viewport(0,0,w,h);g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,T[n][0]);g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,T[n][1]);
    g.uniform2f(u("R"),w,h);for(const[a,v]of[["t",o.t],["k",o.k],["rip",o.rip],["touch",o.touch],["px",d],["depth",o.depth||0]])g.uniform1f(u(a),v);
    g.uniform4f(u("pic"),o.x*d,o.y*d,o.w*d,s.asp);g.uniform3fv(u("geo"),s.geo);s.c.forEach((c,i)=>g.uniform3fv(u("c"+i),c));g.uniform3fv(u("tl"),s.l);g.uniform3fv(u("tu"),s.u);
    g.drawArrays(g.TRIANGLES,0,3);
  };
  F.need("midtown").then(()=>{F.state="ok";document.dispatchEvent(new Event("cvfx"))},fail);
};
})();
