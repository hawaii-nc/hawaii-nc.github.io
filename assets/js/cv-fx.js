/* Convergence effects renderer (WebGL2). One canvas, moved to whichever cinematic is on screen:
     mode 0  the hero: two cities closing, storm sky, light shafts, a seam of light, lightning, dust, the impact
     mode 1  the interlude: one skyline twice, an arc between the spires, the touch
     mode 2  the finale behind Contact: the inverted city arriving over Midtown at dusk
   Three passes: the scene (all layers relit in one shader), real 3D rocks (instanced, displaced and lit), then embers.
   convergence.js owns timing and calls draw(). If anything fails, state is "fail" and the layered images underneath stay. */
(function(){
"use strict";
const DIR="assets/img/converge/",F=window.cvFX={state:"idle",draw(){},load,host(){}};
const NOISE=`
float h1(float n){return fract(sin(n*127.1)*43758.5453);}
float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return s;}
`;
const VS=`#version 300 es
in vec2 p;void main(){gl_Position=vec4(p,0.,1.);}`;
const FS=`#version 300 es
precision highp float;
uniform vec2 R;uniform int mode;uniform float t,k,shock,cam,lit,rays;
uniform vec4 W;      // picture: left, top, width, height in pixels
uniform vec4 up4;    // upper city: scale, shift, lower city scale, seam height
uniform vec4 bolt;   // x top, x bottom, seed, strength
uniform vec2 shk;    // camera shake
uniform vec4 sk4;    // interlude: left, top, width, height of the lower skyline in pixels
uniform sampler2D sky,up,low,line,dusk;out vec4 o;
${NOISE}
const vec3 GOLD=vec3(1.,.5,.2),ICE=vec3(.62,.8,1.);
vec3 lin(vec3 c){return c*c;}
vec4 lay(sampler2D s,vec2 u,float l){if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)return vec4(0);return textureLod(s,u,l);}
vec2 uUp(vec2 w){vec2 p=vec2(.5+(w.x-.5)/up4.x,w.y/up4.x-up4.y);p.x+=cam*(.44-p.y)*.09;return vec2(p.x,p.y/.66667);}
vec2 uLow(vec2 w){vec2 p=vec2(.5+(w.x-.5)/up4.z,1.-(1.-w.y)/up4.z);p.x+=cam*(p.y-.66)*.12;return vec2(p.x,(p.y-.5463)/.4537);}
float mipOf(vec2 texel,float px){return max(0.,log2(texel.x/px));}
// jagged channel between two heights; returns glow at this point
float arc(vec2 w,float x0,float x1,float y0,float y1,float s,float asp){
  float v=(w.y-y0)/(y1-y0);if(v<-.02||v>1.02)return 0.;
  float env=sin(clamp(v,0.,1.)*3.1416),x=mix(x0,x1,v)+((n2(vec2(v*7.,s))-.5)*.075+(n2(vec2(v*23.,s+9.))-.5)*.026+(n2(vec2(v*70.,s+4.))-.5)*.008)*(.25+env);
  float d=abs(w.x-x)*asp;return .0011/(d+.0007)*smoothstep(.16,.0,d)+.02*exp(-d*22.);
}
float strike(vec2 w,float y0,float y1,float asp){
  float a=arc(w,bolt.x,bolt.y,y0,y1,bolt.z,asp);
  float ym=mix(y0,y1,.38),xm=mix(bolt.x,bolt.y,.38);
  a+=.45*arc(w,xm,xm+.09*(h1(bolt.z)-.5)*3.,ym,mix(ym,y1,.7),bolt.z+31.,asp);
  a+=.3*arc(w,mix(bolt.x,bolt.y,.6),bolt.y-.13*(h1(bolt.z+2.)-.5)*2.,mix(y0,y1,.6),mix(y0,y1,.92),bolt.z+57.,asp);
  return a*bolt.w;
}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
vec3 hero(vec2 w,float asp,float px){
  float seam=up4.w;vec2 L=vec2(.5,seam);
  vec2 rel=(w-L)*vec2(asp,1.);float rd=length(rel*vec2(.55,1.35));
  // ---- sky: flowing clouds, wound into a slow vortex as the gap closes
  float sw=k*1.1*exp(-rd*3.2);float ca=cos(sw),sa=sin(sw);vec2 rr=rel;rr.y*=2.2;rr=mat2(ca,-sa,sa,ca)*rr;rr.y/=2.2;
  vec2 sp=L+rr/vec2(asp,1.);vec2 su=vec2(sp.x,(sp.y)/.7037);
  float hh=max(0.,.93-su.y),ph=t*.026;vec2 fl=vec2(.1*hh+.006,.016*sin(su.x*7.+su.y*5.)*hh);
  float fa=fract(ph),fb=fract(ph+.5);
  vec3 S=lin(mix(texture(sky,clamp(su-fl*(fa-.5)*1.6,.002,.998)).rgb,texture(sky,clamp(su-fl*(fb-.5)*1.6,.002,.998)).rgb,abs(fa*2.-1.)));
  vec2 cp=vec2(sp.x*asp*1.9-t*.018,sp.y*5.2);float c1=fbm(cp+fbm(cp*1.4+t*.03)*1.3),c2=fbm(cp*2.1+vec2(t*.04,3.));
  float storm=smoothstep(.36,.78,c1)*smoothstep(seam+.1,seam-.24,w.y);
  S=mix(S,S*vec3(.2,.25,.33)+vec3(.006,.009,.014),storm*(.5+.4*k));
  float inner=smoothstep(.2,.8,c2)*exp(-pow(abs(w.x-bolt.x)*asp*2.4,2.))*smoothstep(seam+.05,.25,w.y);
  S+=ICE*inner*lit*.85;
  // ---- the seam: a tear of light that opens between the two cities
  float open=smoothstep(.16,.95,k);
  float wv=(fbm(vec2(w.x*5.-t*.12,t*.16))-.5)*.05;float sy=abs(w.y-seam+wv),sx=exp(-pow(abs(w.x-.5)*asp/(.2+open*1.),2.));
  float fil=pow(1.-abs(2.*fbm(vec2(w.x*9.+t*.22,(w.y-seam)*22.-t*.3))-1.),7.);
  float glow=sx*open*(exp(-sy*(80.-34.*open))*2.2+exp(-sy*9.)*.16+fil*exp(-sy*15.)*1.5);
  S*=1.-.62*open;S+=mix(GOLD,vec3(1.,.86,.66),exp(-sy*60.))*glow;
  vec3 col=S;
  // ---- the city below
  vec2 ul=uLow(w);vec4 B=lay(low,ul,mipOf(vec2(1920.),W.z*up4.z));vec3 bc=B.a>.003?lin(B.rgb/B.a):vec3(0);
  float below=max(0.,w.y-seam),fall=exp(-below*5.5);
  float lum=dot(bc,vec3(.3,.6,.1));
  bc*=mix(1.12,.4,smoothstep(.0,.8,k)*(1.-fall*.6)); // shadow of the city above
  bc+=bc*GOLD*fall*open*4.5+bc*ICE*lit*2.2*exp(-abs(w.x-bolt.y)*asp*2.6);
  // windows: warm highlights flicker out block by block as power fails
  float warm=smoothstep(.02,.16,bc.r-bc.b*1.02),cell=h2(floor(ul*vec2(90.,40.)));
  bc+=GOLD*warm*lum*(1.3*step(k*.9,cell)-.4*step(cell,k*.9)+.35*sin(t*(9.+cell*17.)+cell*60.)*step(abs(cell-k*.9),.09));
  float haze=fbm(vec2(w.x*asp*3.+t*.03,w.y*9.-t*.012))*exp(-below*8.)*smoothstep(-.02,.05,below);
  bc=mix(bc,mix(vec3(.10,.14,.18),GOLD*.3,open*fall),haze*(.5+.1*open));
  col=mix(col,bc,B.a);
  // ---- light shafts pouring out of the gap, blocked by the hanging rock
  float R1=0.;vec2 st=(L-w)/rays*.82,q=w+st*h2(gl_FragCoord.xy+fract(t)*61.);float dec=1.;
  for(float i=0.;i<rays;i++){float al=lay(up,uUp(q),3.).a,ba=lay(low,uLow(q),3.).a;
    float e=exp(-abs(q.y-seam)*11.)*exp(-pow(abs(q.x-.5)*asp*1.1,2.));R1+=e*(1.-al)*(1.-ba*.75)*dec;dec*=.95;q+=st;}
  R1/=rays;vec3 shaft=GOLD*R1*(.12+1.05*open);
  // ---- the city above
  vec2 uu=uUp(w);uu.x+=(n2(vec2(uu.y*40.,t*24.))-.5)*.0009*k;
  float um=mipOf(vec2(1920.),W.z*up4.x);vec4 A=lay(up,uu,um);vec3 ac=A.a>.003?lin(A.rgb/A.a):vec3(0);
  float above=max(0.,seam-w.y),af=exp(-above*5.);
  float rim=clamp(A.a-lay(up,uu+vec2(0.,.012),um+1.5).a,0.,1.)+.5*clamp(A.a-lay(up,uu+vec2(.004*sign(.5-w.x),.003),um+1.).a,0.,1.);
  ac=ac*mix(.95,.5,open)+ac*GOLD*af*open*5.+GOLD*rim*(.05+.8*open)*exp(-above*3.)+ac*ICE*lit*2.6*exp(-abs(w.x-bolt.x)*asp*2.2)+ICE*rim*lit*.4;
  float mist=fbm(vec2(w.x*asp*2.6-t*.022,w.y*7.+t*.01));ac=mix(ac,vec3(.075,.1,.135)+GOLD*open*.06,mist*smoothstep(.12,.52,uu.y)*.36);
  col=mix(col,ac,A.a);
  // ---- dust pouring off the broken edges
  float src=0.;for(float i=1.;i<5.;i++)src+=lay(up,uUp(w-vec2(.0025*sin(i*3.+w.y*30.),.022*i)),3.).a*(1.2-i*.22);
  float dst=fbm(vec2(w.x*asp*24.,w.y*10.-t*.55))*fbm(vec2(w.x*asp*7.+3.,w.y*4.-t*.3));
  float dust=clamp(src*.4,0.,1.)*(1.-A.a)*smoothstep(.13,.42,dst)*smoothstep(.34,.5,w.y);
  col=mix(col,vec3(.13,.115,.1)+GOLD*open*af*.5,dust*(.42+.35*k));
  col+=shaft;
  // ---- lightning
  col+=ICE*strike(w,seam-.17,seam+.1,asp)*(1.-A.a*.6);
  return col*mix(.72,1.,smoothstep(.15,.7,abs(w.y-.5)*1.4+open*.8));
}
vec2 cv(vec2 f,vec4 r){return (f-r.xy)/r.zw;}
vec3 meet(vec2 f,float asp){
  vec2 s=f/R;float m=abs(s.y-.5);
  // both skylines share one texture; the upper one is upside down
  bool top=f.y<R.y*.5;
  vec2 a=cv(f,sk4),b=cv(vec2(f.x,R.y-f.y),sk4);
  float mp=mipOf(vec2(2000.),sk4.z);vec3 A=lin(textureLod(line,clamp(a,.001,.999),mp).rgb),B=lin(textureLod(line,clamp(b,.001,.999),mp).rgb);
  float gd=.5-.12*k,wa=smoothstep(.0,.42,a.y)*step(a.y,1.),wb=smoothstep(.0,.42,b.y)*step(b.y,1.);
  vec2 cp=vec2(s.x*asp*2.-t*.03,(s.y-.5)*7.);float c=fbm(cp+fbm(cp*1.3+t*.04)*1.5),c2=fbm(cp*2.3-t*.06);
  vec3 fog=mix(vec3(.018,.026,.04),vec3(.105,.13,.16),smoothstep(.28,.78,c));
  float X=(sk4.x+.5597*sk4.z)/R.x,dx=abs(s.x-X)*asp;
  float hot=smoothstep(.35,1.,k),core=exp(-dx*2.4-m*7.);
  fog+=GOLD*hot*(core*.55+exp(-m*34.-dx*1.2)*1.1*(.3+c2))+ICE*lit*exp(-dx*2.2)*smoothstep(.3,.8,c2)*.7;
  A*=mix(vec3(.62,.72,.9),vec3(1.),smoothstep(.5,.75,a.y))*gd*(.45+.9*smoothstep(.2,.75,c));B*=mix(vec3(.62,.72,.9),vec3(1.),smoothstep(.5,.75,b.y))*gd*(.45+.9*smoothstep(.2,.75,c));
  A=mix(fog,A,wa);B=mix(fog,B,wb);
  vec3 col=top?mix(B,A,wa*.5*(1.-wb)):mix(A,B,wb*.5*(1.-wa));
  float ov=min(wa,wb);col=mix(col,min(A,B),smoothstep(0.,.6,ov));
  col+=col*GOLD*hot*2.6*core+col*ICE*lit*2.*exp(-dx*3.);
  float ms=fbm(vec2(s.x*asp*3.+t*.05,s.y*6.));col=mix(col,fog*1.15,ms*exp(-m*3.4)*.6*(1.-hot*.5));
  // the arc from spire to spire: thin at first, continuous once they are close
  float gap=max(.004,(sk4.y+.055*sk4.w)/R.y-.5);
  float on=smoothstep(.42,.05,gap)*(.35+.65*n2(vec2(t*11.,2.)));
  if(k>.25){float z=arc(s,X,X,.5-gap,.5+gap,floor(t*9.),asp)+.6*arc(s,X,X+.004,.5-gap,.5+gap,floor(t*7.)+40.,asp);col+=mix(ICE,GOLD,hot)*z*on*1.3;}
  col+=GOLD*exp(-length(vec2(dx,m))*mix(40.,9.,hot))*hot*hot*1.7;
  col+=ICE*strike(s,.08,.92,asp)*.8;
  return col;
}
vec3 finale(vec2 f,float asp){
  vec2 s=f/R;vec2 a=cv(f,sk4);vec3 col=lin(textureLod(dusk,clamp(a,.001,.999),mipOf(vec2(1800.),sk4.z)).rgb)*1.05;
  float skyM=smoothstep(.62,.36,a.y);
  vec2 cp=vec2(s.x*asp*2.2-t*.02,s.y*6.);float c=fbm(cp+fbm(cp*1.5+t*.03)*1.4),c2=fbm(cp*2.+t*.05);
  col=mix(col,col*.25+vec3(.03,.018,.022),smoothstep(.35,.75,c)*skyM*.85);
  col+=vec3(1.,.36,.2)*smoothstep(.4,.9,c2)*exp(-abs(a.y-.53)*9.)*.28*skyM;
  col+=vec3(.9,.7,.8)*lit*smoothstep(.3,.8,c2)*exp(-abs(s.x-bolt.x)*asp*2.)*skyM*.7;
  // the inverted city, low enough to touch the mast
  vec2 w=(f-W.xy)/W.zw;vec2 u=uUp(w);float um=mipOf(vec2(1920.),W.z*up4.x);vec4 A=lay(up,u,um);vec3 ac=A.a>.003?lin(A.rgb/A.a):vec3(0);
  float rim=clamp(A.a-lay(up,u+vec2(0.,.014),um+1.5).a,0.,1.);
  ac=ac*vec3(.62,.5,.5)+ac*vec3(1.,.42,.25)*smoothstep(.2,.95,u.y)*2.6+vec3(1.,.42,.24)*rim*.3+ac*lit*2.*exp(-abs(s.x-bolt.x)*asp*2.);
  float ms=fbm(vec2(w.x*asp*2.6-t*.02,w.y*7.));ac=mix(ac,vec3(.12,.06,.06),ms*smoothstep(.2,.7,u.y)*.45);
  col=mix(col,ac,A.a);
  float src=0.;for(float i=1.;i<4.;i++)src+=lay(up,uUp(w-vec2(0.,.024*i)),3.).a*.4;
  col=mix(col,vec3(.16,.08,.07),clamp(src,0.,1.)*(1.-A.a)*smoothstep(.15,.45,fbm(vec2(w.x*asp*22.,w.y*9.-t*.5))*fbm(vec2(w.x*9.,w.y*4.-t*.3))*1.3)*.6);
  col+=vec3(1.,.8,.85)*strike(s,.22,.62,asp)*(1.-A.a*.7)*.8;
  return col;
}
void main(){
  vec2 f=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y)+shk*R.y;float asp=R.x/R.y;
  // impact: a pressure ring that bends everything it passes through
  vec2 C=mode==0?vec2(W.x+W.z*.5,W.y+W.w*up4.w):vec2(sk4.x+.5597*sk4.z,R.y*.5);
  vec2 d=(f-C)/R.y;float dl=length(d*vec2(1.,1.25)),rad=shock*1.75,ring=0.;
  if(shock>0.&&shock<1.){float w=.035+shock*.09,z=(dl-rad)/w;ring=exp(-z*z*(z>0.?5.:1.))*(1.-shock);f-=normalize(d+1e-5)*ring*z*.05*R.y+normalize(d+1e-5)*ring*.045*R.y;}
  vec3 col=mode==0?hero((f-W.xy)/W.zw,W.z/W.w,1.):mode==1?meet(f,asp):finale(f,asp);
  float sp=ring*(.35+1.1*pow(n2(vec2(atan(d.y,d.x)*26.,shock*7.)),2.));col+=GOLD*sp*1.1+col*ring*.9;if(shock>0.)col*=1.-.35*smoothstep(rad,rad*.3,dl)*(1.-shock);
  float burst=shock>0.?exp(-shock*7.)*smoothstep(0.,.05,shock):0.;col+=vec3(1.,.74,.45)*burst*(exp(-dl*3.)*1.5+exp(-abs(d.y)*26.-abs(d.x)*1.1)*1.6);
  // lens: vignette, filmic curve, grain
  vec2 s=gl_FragCoord.xy/R-.5;col*=1.-dot(s,s)*.85;col=aces(col*1.32);
  float gr=h2(gl_FragCoord.xy+fract(t*7.)*311.)-.5;
  o=vec4(sqrt(col)+gr*.028,1.);
}`;
/* rocks: one icosphere, displaced differently per instance, tumbling. Some fall, and as the cities close some start to rise */
const RV=`#version 300 es
precision highp float;in vec3 v;in vec4 a,b;uniform float t,k,shock,asp;uniform vec2 ctr;uniform float amt;out vec3 P,N0;out float Z,fade;flat out float sd;
${NOISE}
mat3 rot(vec3 u,float a){float c=cos(a),s=sin(a);u=normalize(u);return mat3(c+u.x*u.x*(1.-c),u.x*u.y*(1.-c)+u.z*s,u.x*u.z*(1.-c)-u.y*s,u.x*u.y*(1.-c)-u.z*s,c+u.y*u.y*(1.-c),u.y*u.z*(1.-c)+u.x*s,u.x*u.z*(1.-c)+u.y*s,u.y*u.z*(1.-c)-u.x*s,c+u.z*u.z*(1.-c));}
void main(){
  sd=a.w;vec3 p=v;float r=.72+.5*n2(v.xy*1.5+a.w*17.+v.z)+.22*n2(v.yz*3.6+a.w*31.);
  p*=r;for(float i=0.;i<9.;i++){vec3 c=normalize(vec3(h1(a.w+i*3.1),h1(a.w+i*5.7),h1(a.w+i*8.3))-.5);float d=dot(p,c)-(.42+.3*h1(a.w*2.+i));if(d>0.)p-=c*d;}p*=vec3(1.25,.7+.6*h1(a.w*9.),.8+.5*h1(a.w*5.));
  float sz=b.x,z=b.y;mat3 M=rot(vec3(h1(a.w),h1(a.w+1.)-.5,h1(a.w+2.)-.3),t*b.w+a.w*6.);
  float rise=step(.62,h1(a.w*3.))*smoothstep(.3,.6,k);
  float cyc=fract(a.y+t*b.z*(1.+k*.5));float y=mix(1.25-cyc*2.5,-1.25+cyc*2.5,rise);
  vec3 c=vec3(a.x*(1.6+z*.55),y*(1.+z*.42),-z);
  c.xy+=normalize(c.xy-ctr+.001)*sin(min(1.,shock*1.6)*3.1416)*.5/(1.+z*.4);
  vec3 q=M*p*sz*amt+c;P=M*p;N0=p;Z=z;fade=smoothstep(0.,.08,cyc)*smoothstep(1.,.9,cyc);
  float w=1.+z*.55;gl_Position=vec4(q.x/asp,q.y,(z*.1-q.z*0.+.02-P.z*sz*.05)*w,w);
}`;
const RF=`#version 300 es
precision highp float;in vec3 P,N0;in float Z,fade;flat in float sd;uniform vec3 warm,cool,fogc;uniform float k,lit;out vec4 o;
${NOISE}
void main(){if(fade<h2(gl_FragCoord.xy))discard;
  vec3 n=normalize(cross(dFdx(P),dFdy(P)));if(n.z<0.)n=-n;
  vec3 q=N0*5.+sd*7.;float g=(fbm(q.xy+q.z*.7)+fbm(q.yz*1.3+q.x*.6)+fbm(q.zx*2.7+q.y*.5))*.62;n=normalize(n+vec3(dFdx(g),dFdy(g),0.)*-3.2);
  vec3 al=mix(vec3(.030,.025,.021),vec3(.13,.105,.082),smoothstep(.55,1.15,g));
  float key=max(0.,dot(n,normalize(vec3(-.45,.35,.5)))),back=pow(1.-max(0.,n.z),3.);
  vec3 c=al*(cool*(.25+key*1.25)+warm*max(0.,-n.y*.6+.3)*(.3+1.6*k))+warm*back*.11*(.35+k)+cool*back*lit*.25;
  c=mix(c,fogc,clamp((Z-.4)*.17,0.,.72));
  c*=1.35;c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);o=vec4(sqrt(c),1.);}`;
const EV=`#version 300 es
precision highp float;in vec4 e;uniform float t,k,asp,shock,px;uniform vec2 ctr;out float al;out float ht;
${NOISE}
void main(){float z=e.z,l=fract(e.y+t*(.035+.06*fract(e.w*7.)));float x=(e.x+sin(t*.35+e.w*40.+l*7.)*.09+t*.012)*1.;x=mod(x+1.3,2.6)-1.3;
  vec2 p=vec2(x,mix(-1.1,1.15,l)+sin(t*.8+e.w*90.)*.03);p+=normalize(p-ctr+.001)*sin(min(1.,shock*1.5)*3.1416)*.4;
  ht=fract(e.w*13.);al=sin(l*3.1416)*(.45+.55*sin(t*(3.+ht*6.)+e.w*50.))*(.25+.9*k);
  gl_Position=vec4(p,0.,1.);gl_PointSize=px*mix(1.6,z>.93?17.:5.,pow(z,3.));if(z>.93)al*=.22;}`;
const EF=`#version 300 es
precision highp float;in float al,ht;uniform vec3 warm;out vec4 o;void main(){vec2 d=gl_PointCoord-.5;float r=length(d)*2.;float a=smoothstep(1.,.0,r);o=vec4(mix(warm,vec3(1.,.9,.7),ht*.6)*a*a*al,0.);}`;
function sphere(){ // icosahedron, split twice: 320 faces
  const f=(1+Math.sqrt(5))/2;let V=[[-1,f,0],[1,f,0],[-1,-f,0],[1,-f,0],[0,-1,f],[0,1,f],[0,-1,-f],[0,1,-f],[f,0,-1],[f,0,1],[-f,0,-1],[-f,0,1]];
  let T=[[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]].map(t=>t.map(i=>V[i]));
  const nm=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)},mid=(a,b)=>a.map((x,i)=>(x+b[i])/2);
  for(let i=0;i<2;i++)T=T.flatMap(([a,b,c])=>{const x=mid(a,b),y=mid(b,c),z=mid(c,a);return[[a,x,z],[x,b,y],[z,y,c],[x,y,z]]});
  return new Float32Array(T.flat().flatMap(nm));
}
function load(){
  if(F.state!=="idle")return;F.state="loading";const cvs=document.createElement("canvas");cvs.className="cv-fx";cvs.setAttribute("aria-hidden","true");
  const fail=m=>{if(m)console.warn("cv-fx",m);F.state="fail";cvs.remove();document.dispatchEvent(new Event("cvfx"))};
  const g=cvs.getContext("webgl2",{alpha:false,antialias:true,depth:true,powerPreference:"high-performance"});if(!g)return fail();
  const prog=(a,b,names)=>{const p=g.createProgram();for(const[k,s]of[[g.VERTEX_SHADER,a],[g.FRAGMENT_SHADER,b]]){const o=g.createShader(k);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw g.getShaderInfoLog(o);g.attachShader(p,o)}
    g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw g.getProgramInfoLog(p);const u={};for(let i=0,n=g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i<n;i++){const x=g.getActiveUniform(p,i).name;u[x]=g.getUniformLocation(p,x)}return{p,u}};
  let S,K,E;try{S=prog(VS,FS);K=prog(RV,RF);E=prog(EV,EF)}catch(e){return fail(e)}
  const buf=d=>{const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,d,g.STATIC_DRAW);return b};
  const vao=(p,L)=>{const v=g.createVertexArray();g.bindVertexArray(v);for(const[n,d,s,st,of,dv]of L){g.bindBuffer(g.ARRAY_BUFFER,d);const l=g.getAttribLocation(p,n);if(l<0)continue;g.enableVertexAttribArray(l);g.vertexAttribPointer(l,s,g.FLOAT,false,st,of);if(dv)g.vertexAttribDivisor(l,1)}return v};
  const tri=buf(new Float32Array([-1,-1,3,-1,-1,3])),geo=sphere(),ico=buf(geo),NR=150,NE=420,r=Math.random,inst=new Float32Array(NR*8),em=new Float32Array(NE*4);
  for(let i=0;i<NR;i++){const near=i<3,z=near?-.35-r()*.25:.4+Math.pow(r(),.7)*5;inst.set([r()*2-1,r(),0,r()*10,near?.07+r()*.07:.008+Math.pow(r(),5)*.07,z,(near?.03:.018+r()*.03),(r()-.5)*(near?.9:1.7)],i*8)}
  for(let i=0;i<NE;i++)em.set([r()*2.6-1.3,r(),r(),r()],i*4);
  const ib=buf(inst),eb=buf(em),vS=vao(S.p,[["p",tri,2,0,0]]),vK=vao(K.p,[["v",ico,3,0,0],["a",ib,4,32,0,1],["b",ib,4,32,16,1]]),vE=vao(E.p,[["e",eb,4,0,0]]);
  g.useProgram(S.p);const an=g.getExtension("EXT_texture_filter_anisotropic");
  const tex=(i,n,src)=>new Promise((ok,no)=>{const im=new Image();im.onerror=no;im.onload=()=>{try{g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,g.createTexture());g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
      g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);g.generateMipmap(g.TEXTURE_2D);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
      for(const w of[g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,w,g.CLAMP_TO_EDGE);g.useProgram(S.p);g.uniform1i(S.u[n],i);ok()}catch(e){no(e)}};im.src=DIR+src});
  const later=new Set();
  F.need=m=>{const L={1:[3,"line","skyline.webp"],2:[4,"dusk","dusk.webp"]}[m];if(!L||later.has(m))return;later.add(m);tex(...L).then(()=>F["r"+m]=true,()=>{})};
  F.host=h=>{if(cvs.parentNode!==h)h.insertBefore(cvs,h.querySelector("[data-fx]"));return cvs};
  cvs.addEventListener("webglcontextlost",e=>{e.preventDefault();fail("context lost")});
  const C={0:[[1,.5,.22],[.6,.74,.95],[.06,.075,.095]],1:[[1,.52,.25],[.55,.7,.9],[.05,.065,.085]],2:[[1,.4,.22],[.6,.5,.62],[.1,.05,.055]]};
  F.draw=(m,o)=>{
    const w=Math.round(o.W*o.dpr),h=Math.round(o.H*o.dpr),d=o.dpr;if(cvs.width!==w||cvs.height!==h){cvs.width=w;cvs.height=h}
    g.viewport(0,0,w,h);g.disable(g.BLEND);g.disable(g.DEPTH_TEST);g.useProgram(S.p);const u=S.u,sc=v=>v.map(x=>x*d);
    g.uniform2f(u.R,w,h);g.uniform1i(u.mode,m);for(const[n,v]of[["t",o.t],["k",o.k],["shock",o.shock||0],["cam",o.cam||0],["lit",o.lit||0],["rays",o.rays||12]])g.uniform1f(u[n],v);
    g.uniform4fv(u.W,sc(o.world||[0,0,1,1]));g.uniform4fv(u.up4,o.up||[1,0,1,.6]);g.uniform4fv(u.bolt,o.bolt||[0,0,0,0]);g.uniform2fv(u.shk,o.shake||[0,0]);g.uniform4fv(u.sk4,sc(o.pic||[0,0,1,1]));
    g.bindVertexArray(vS);g.drawArrays(g.TRIANGLES,0,3);
    const asp=o.W/o.H,ctr=o.ctr||[0,0],[wa,co,fo]=C[m],n=Math.round(NR*(o.rocks==null?1:o.rocks));
    if(n){g.enable(g.DEPTH_TEST);g.clear(g.DEPTH_BUFFER_BIT);g.useProgram(K.p);const q=K.u;for(const[a,v]of[["t",o.t],["k",o.k],["shock",o.shock||0],["asp",asp],["amt",o.amt||1],["lit",o.lit||0]])g.uniform1f(q[a],v);
      g.uniform2fv(q.ctr,ctr);g.uniform3fv(q.warm,wa);g.uniform3fv(q.cool,co);g.uniform3fv(q.fogc,fo);g.bindVertexArray(vK);g.drawArraysInstanced(g.TRIANGLES,0,geo.length/3,n);g.disable(g.DEPTH_TEST)}
    g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);g.useProgram(E.p);const q=E.u;for(const[a,v]of[["t",o.t],["k",o.k],["asp",asp],["shock",o.shock||0],["px",d*Math.max(.8,o.H/900)]])if(q[a])g.uniform1f(q[a],v);
    g.uniform2fv(q.ctr,ctr);g.uniform3fv(q.warm,wa);g.bindVertexArray(vE);g.drawArrays(g.POINTS,0,o.W<700?170:NE);
  };
  Promise.all([tex(0,"sky","sky.webp"),tex(1,"up","upper.webp"),tex(2,"low","lower.webp")]).then(()=>{F.state="ok";document.dispatchEvent(new Event("cvfx"))},fail);
}
})();
