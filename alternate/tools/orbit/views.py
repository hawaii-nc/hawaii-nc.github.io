"""The three still views further down the page: the docking rings, the double sunset, and the scout's window (its cabin is cabin.py).
  python3 views.py <dock|suns|window> <d|p> <scale> <far spp> <near spp> <out> [quality]"""
import sys,os,math,json,subprocess,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import path,film,comp,grade
W=os.environ["ORBIT_WORK"];HERE=os.path.dirname(os.path.abspath(__file__));X=lambda a,b:[a[i]*b for i in range(3)];add=lambda *v:tuple(sum(c) for c in zip(*v));dot=lambda a,b:sum(x*y for x,y in zip(a,b))
def basis(f,up,roll=0):
    f=path.unit(f);r=path.unit(path.cross(f,up));u=path.cross(r,f);a=math.radians(roll);U=add(X(u,math.cos(a)),X(r,math.sin(a)));return f,U,path.cross(f,U)
def view(name,tall):
    S=dict(suna=path.SUNA,sunb=path.SUNB,cola=path.COLA,colb=path.COLB,W=900 if tall else 1920,H=1600 if tall else 1080,drift=(0,0),h=1e6,ice=0,flood=2300,fill=4.,stars=.0,dock=(0,0,0,0),i=0,s=name,blur=0,g={})
    if name=="dock":
        f=path.ang(-84,-8);sun=path.SUNA;up=add(sun,X(f,-dot(sun,f)));f,u,r=basis(f,path.unit(up),-30);tw=.255 if tall else .40;gd=path.unit(add(f,X(r,-.13),X(u,-.10 if not tall else -.22)));S.update(pos=X(gd,-3.9),tanw=tw,exp=2.4,flood=350,fill=1.7,emit=dict(lampg=4,lampr=4,lit=.35),dock=(.50,.035,.02,.6),ypr=(112,-5,14),focus=7.4 if not tall else 9.6,fstop=.9,blur=6)
        d=8.4 if not tall else 10.8;c=add(X(f,d),X(r,(.17 if not tall else .02)*tw*d),X(u,(.03 if not tall else .10)*tw*d*S["H"]/S["W"]));S["ringat"]=c
    if name=="suns":
        mid=path.unit(add(X(path.SUNA,.62),X(path.SUNB,.38)));e=math.radians(11.0);_,up,_=basis(mid,(0,0,1),-46);n=add(X(up,math.cos(e)),X(mid,-math.sin(e)));alt=1.045;tw=.33 if tall else .52
        f,u,r=basis(add(X(mid,1),X(up,-.10 if not tall else -.20),X(path.cross(mid,up),-.18 if not tall else -.02)),up,2.5);S.update(pos=add(path.MOON,X(n,path.MOONR*alt)),tanw=tw,exp=1.15,flood=900,fill=2.,ypr=(64,3,16),g=dict(contrast=1.2),**(lambda d,x,y:dict(ship=add(X(f,d),X(r,d*tw*x),X(u,d*tw*y*S['H']/S['W'])),dist=d))(*((250,-.52,.25) if not tall else (330,-.40,.20))),far=dict(mlon=2.2,mhaze=.05,mair=.18))
    if name=="window": # the giant a fat crescent to the right, its rings across the pane, the big sun out of frame up and to the left
        gd=path.ang(-55,-15);sp=path.unit(add(path.SUNA,X(gd,-dot(path.SUNA,gd))));_,u0,r0=basis(gd,sp,42);f,u,r=basis(add(gd,X(r0,-.10 if not tall else -.05),X(u0,-.12 if not tall else -.10)),u0);S.update(pos=X(gd,-4.0),tanw=.66 if not tall else .43,exp=2.7,fill=1.5,cabin=26,colb=(.10,.135,.19),tilt=4.6 if not tall else 6,pan=0,eye=(0,0,0) if not tall else(.75,-.6,.2),focus=7.6,fstop=3.2,plane=(-1.35,7.0,.35,-24,16,28),ship=(0,0,0),dist=1,ypr=(0,0,0))
    S.update(fwd=f,up=u,right=r);return S
def bow(S):
    F,U,Q=S["fwd"],S["up"],S["right"];y,p,_=[math.radians(v) for v in S["ypr"]];return path.unit(add(X(add(X(F,math.cos(y)),X(Q,-math.sin(y))),math.cos(p)),X(U,math.sin(p))))
if __name__=="__main__":
    name,fmt,sc,fs,ns,out=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6];S=view(name,fmt=="p");tag=f"{W}/view_{name}_{fmt}_{sc:g}";os.makedirs(tag,exist_ok=True)
    if "ringat" in S:S["ship"]=add(S["ringat"],X(bow(S),-28.6));S["dist"]=9
    b=tag+"/0";S.update(scale=sc,out=b+".near.exr",env=b+".env.exr",light=b+".light",far_=b+".far");k=S.pop("far",{});S["far"]=S.pop("far_");w,h=int(S["W"]*sc),int(S["H"]*sc)
    P=film.path.job;film.path.job=lambda st,o,tex,res,spp,near=(0,0),**q:P(st,o,tex,res,spp,near,**{**q,**k});film.far(S,fs)
    if name=="window":
        fj=b+".json";json.dump(S,open(fj,"w"));r=subprocess.run([os.environ["BLENDER"],"-b","-P",HERE+"/cabin.py","--",fj,str(ns)],capture_output=True,text=True);print("\n".join([l for l in (r.stdout+r.stderr).splitlines() if "Error" in l or "Traceback" in l or l.startswith((" ","cabin"))][:20]))
    else:print("\n".join(film.near([S],[S],ns)[:20]))
    a=np.fromfile(S["far"],np.float32).reshape(h,w,7)
    if S["blur"]:
        for c in range(7):a[...,c]=gaussian_filter(a[...,c],S["blur"]*sc)
    lt=[np.array(list(map(float,l.split()))) for l in open(S["light"])];im=Image.fromarray(np.uint8(comp.frame(S,a,comp.exr(S["out"]),lt,seed=3,**S["g"])*255+.5));im.save(out,**(dict(quality=int(sys.argv[7]),method=6) if len(sys.argv)>7 else dict(quality=93)))
