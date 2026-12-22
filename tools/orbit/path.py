"""The one camera move behind both cuts of the film. state(s, tall) gives everything both renderers need for film time s in 0..1.
Far scene: planet radii. Near scene: metres, camera at the origin, axes shared with the far scene (z = ring normal, +x toward the big sun)."""
import math,json,sys
def pchip(xs,ys,x):
    n=len(xs)
    if x<=xs[0]:return ys[0]
    if x>=xs[-1]:return ys[-1]
    h=[xs[i+1]-xs[i] for i in range(n-1)];d=[(ys[i+1]-ys[i])/h[i] for i in range(n-1)];m=[0]*n
    for i in range(1,n-1):
        if d[i-1]*d[i]>0:a=2*h[i]+h[i-1];b=h[i]+2*h[i-1];m[i]=(a+b)/(a/d[i-1]+b/d[i])
    m[0]=d[0]*.5;m[-1]=0
    i=max(j for j in range(n-1) if xs[j]<=x);t=(x-xs[i])/h[i];return ys[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+ys[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1)
def key(tab,s):return [pchip([r[0] for r in tab],[r[k] for r in tab],s) for k in range(1,len(tab[0]))]
def ang(az,el):a,e=math.radians(az),math.radians(el);return (math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))
cross=lambda a,b:(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):l=math.sqrt(sum(x*x for x in a));return tuple(x/l for x in a)
R_M=6.0e7;SUNA=ang(0,9);SUNB=ang(-6.0,13.6);COLA=(1.0,.755,.475);COLB=(.27,.36,.50);CROSS=.59
#      s     x      y
XY=[(0,-3.10,.775),(.11,-3.04,.832),(.22,-2.93,.935),(.32,-2.74,1.02),(.40,-2.53,1.09),(.48,-2.36,1.16),(CROSS,-2.24,1.27),(.66,-2.20,1.42),(.72,-2.14,1.68),(.80,-2.03,2.10),(.90,-1.80,2.48),(1,-1.70,2.62)]
#      s    asinh(height above the ring plane / 15 m)
HT=[(0,9.0),(.12,9.6),(.24,11.4),(.34,12.0),(.42,11.0),(.48,8.4),(.53,4.8),(.56,2.2),(CROSS,0),(.62,-2.2),(.655,-4.8),(.70,-8.8),(.76,-11.5),(.86,-12.0),(1,-12.0)]
#      s    look azimuth, elevation, roll, tan(half width)
LOOK=[(0,8.5,2.3,-5,.364),(.13,7.5,2.6,-5,.364),(.26,4.0,2.0,-5,.37),(.40,-1.0,.4,-5.5,.39),(CROSS,-5,.6,-6,.42),(.66,1,2.4,-4,.45),(.75,15,2.4,0,.50),(.86,18.5,1.4,1.5,.53),(1,16.5,.8,2,.54)]
LOOKT=[(0,6.5,1.0,-6,.200),(.13,6,1.2,-6,.200),(.26,3.2,1.0,-6,.205),(.40,-.6,-.6,-6,.215),(CROSS,-4,-.4,-6,.225),(.66,1,1.0,-4,.25),(.75,11.5,.6,0,.34),(.86,14,-1.0,1.5,.40),(1,13.2,-1.8,2,.425)]
#      s    ship: screen x, y (-1..1), distance m, yaw (0 = bow away from us, 90 = bow left), pitch, roll
SHIP=[(0,.115,.105,820,58,4,12),(.13,.105,.06,700,59,4,12),(.26,.15,-.06,520,60,4,13),(.40,.20,-.12,230,60,3,15),(CROSS,.17,-.10,128,61,2,17),(.66,.20,-.13,112,64,0,18),(.76,.30,-.18,94,67,-4,20),(.88,.38,-.24,70,66,-8,24),(1,.42,-.25,60,64,-9,25)]
SHIPT=[(0,-.10,-.01,1300,58,4,12),(.13,-.10,-.035,1120,59,4,12),(.26,-.04,-.10,820,60,4,13),(.40,.02,-.14,400,60,3,15),(CROSS,0,-.14,232,60,2,17),(.66,.05,-.15,205,62,0,18),(.76,.10,-.17,152,64,-4,20),(.88,.20,-.19,104,63,-8,24),(1,.26,-.20,86,61,-9,25)]
#      s    gap between the rings, m; sideways and vertical offset; roll error in degrees
DOCK=[(0,150,30,-14,30),(.62,110,22,-10,24),(.73,46,8,-3.5,14),(.83,17,1.6,-.7,6),(.91,4.2,.18,-.08,1.5),(.96,.0,0,0,0),(1,0,0,0,0)]
#      s    exposure in stops, star gain
EXPO=[(0,.95,1.05),(.10,.90,.90),(.155,.60,.34),(.21,-.35,.03),(.27,-.85,0),(.40,-.85,0),(CROSS,-.45,0),(.66,-.05,0),(.80,.25,0),(1,.35,0)]
#      s    bounce light gain, floodlights in watts
FILL=[(0,4.5,9000),(.13,3.6,7000),(.21,1.6,2200),(.40,1.4,1500),(.62,3.0,2100),(.80,9.0,2700),(1,11.0,2700)]
MOON=(-1.520,2.760,-.0626);MOONR=.060
def state(s,tall=False):
    x,y=key(XY,s);h=15*math.sinh(key(HT,s)[0]);az,el,ro,tw=key(LOOKT if tall else LOOK,s);f=ang(az,el);r=unit(cross(f,(0,0,1)));u=cross(r,f);a=math.radians(ro);U=tuple(u[i]*math.cos(a)+r[i]*math.sin(a) for i in range(3));Rt=cross(f,U)
    W,H=(900,1600) if tall else (1920,1080);sx,sy,d,yaw,pit,rol=key(SHIPT if tall else SHIP,s);d=math.exp(key([(k[0],math.log(k[3])) for k in(SHIPT if tall else SHIP)],s)[0]);c=[f[i]+Rt[i]*sx*tw+U[i]*sy*tw*H/W for i in range(3)];c=[v*d for v in c]
    # drift through the ice: how far the camera has moved in the ring's own frame
    w=key(HT,s)[0];along=-15*math.sinh(max(-8,min(8,w*.80)))*2.1
    g,dy,dz,dr=key(DOCK,s);ev,st=key(EXPO,s);fi,fd=key(FILL,s)
    # near the ring the camera stays over one even stretch of it, and the sun that reaches the ship through the ice changes smoothly
    a=abs(h);sm=lambda lo,hi,v:(lambda t:t*t*(3-2*t))(max(0,min(1,math.log(max(v,1e-3)/lo)/math.log(hi/lo))));rc=math.hypot(x,y);hold=1-sm(3e4,6e5,a);thru=1 if h>=0 or a>6e4 else 1-.5*min(1,a/15)*(1-sm(3e3,6e4,a))
    return dict(roff=((2.5828 if h>0 else 2.6028)-rc)*hold,rcam=rc,thru=thru,s=s,W=W,H=H,pos=(x,y,h/R_M),h=h,fwd=f,up=U,right=Rt,tanw=tw,ship=c,dist=d,ypr=(yaw,pit,rol),dock=(g,dy,dz,dr),drift=(along*math.cos(math.radians(-8)),along*math.sin(math.radians(-8))),exp=2**ev,fill=fi,flood=fd,stars=st)
def job(st,out,tex,res,spp,near=(0,0),**k):
    j=dict(tex=tex,ri=1.2,ro=2.72,suna=SUNA,sunacol=COLA,sunarad=.0135,sunb=SUNB,sunbcol=COLB,sunbrad=.0016,moon=MOON,moonr=MOONR,mlon=1.047,mair=.42,mhaze=.6,lon=0,pos=st["pos"],fwd=st["fwd"],up=st["up"],tanw=st["tanw"],res=res,spp=spp,near=near,out=out,roff=st.get("roff",0),rcam=st.get("rcam",2.6));j.update(k);sv=lambda v:" ".join(repr(float(x)) if not isinstance(x,str) else x for x in v) if isinstance(v,(tuple,list)) else str(v)
    return "\n".join(f"{a} {sv(b)}" for a,b in j.items())
# The film runs on 81 evenly spaced moments; around the ring crossing, where the ice streams past, each step is split further so the passage gets time and stays clean.
SUB={34:2,35:3,36:2,41:2,42:3,43:4,44:5,45:5,46:5,47:5,48:5,49:4,50:3,51:3,52:3,53:4,54:4,55:4,56:4,57:3,58:2,59:2,60:2,61:2,64:2,65:2,66:2,67:2,68:2,69:2,70:2,71:2,72:2,73:2,74:2,75:2,76:2,77:2}
def times(n=81):
    t=[(i,j,SUB.get(i,1) if n==81 else 1) for i in range(n) for j in range((SUB.get(i,1) if n==81 else 1) if i<n-1 else 1)]
    return [x for x in t if x[:2]!=(57,1)]  # a single dense ringlet crosses both suns in this one frame and would flash
