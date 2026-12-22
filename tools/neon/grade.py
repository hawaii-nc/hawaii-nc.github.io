"""The finishing pass: light hanging in the wet air around every sign, bloom, film curve, grain.
   python3 grade.py <exr dir> <out dir> <lights.json> [quality] [--png] [--dawn] [names...]"""
import sys,os,json,numpy as np,cv2,OpenEXR
from concurrent.futures import ProcessPoolExecutor as Pool
def read(p):
    f=OpenEXR.File(p,separate_channels=True);c=f.channels();k={n.split(".",1)[-1]:v.pixels for n,v in c.items()}
    g=lambda n:np.asarray(k[n],"f4");return np.stack([g("Combined."+x) for x in "RGB"],-1),np.clip(g("Depth.Z"),0,9000)
def airlight(d,cam,lights,fov,k):
    h,w=d.shape;M=np.array(cam);f=.5/np.tan(fov/2);x,y=np.meshgrid((np.arange(w)+.5)/w-.5,(.5-(np.arange(h)+.5)/h)*h/w);v=np.stack([x/f,y/f,-np.ones_like(x)],-1);v/=np.linalg.norm(v,axis=-1)[...,None];v=(v@M[:3,:3].T).astype("f4");o=M[:3,3]
    out=np.zeros((h,w,3),"f4")
    for q in lights:
        l=np.array(q["p"])-o;L=np.linalg.norm(l)
        if L>q.get("far",2600):continue
        b=v@l.astype("f4");p=np.sqrt(np.maximum(L*L-b*b,0)+q["r"]**2);a=(np.arctan((d-b)/p)+np.arctan(b/p))/p
        out+=(a*q["e"]*np.exp(-L/2600-p/(9*q["r"])))[...,None]*np.array(q["c"],"f4")
    az=np.arctan2(v[...,0],v[...,1])*9;el=v[...,2]*11;n=cv2.remap(SMOKE,((az*22)%1024).astype('f4'),((el*22+az*5)%1024).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);return out*(k*(.45+1.1*n))[...,None]
def fbm(n=1024):
    r=np.random.default_rng(3);o=np.zeros((n,n),"f4");a=1.
    for k in(4,8,16,32,64,128):t=np.tile(r.random((k,k)).astype("f4"),(3,3));o+=a*cv2.resize(t,(n*3,n*3),interpolation=cv2.INTER_CUBIC)[n:2*n,n:2*n];a*=.55
    o-=o.min();return o/o.max()
SMOKE=fbm()
def blur(a,s):
    if s<6:return cv2.GaussianBlur(a,(0,0),s)
    k=max(1,int(s/3));h,w=a.shape[:2];q=cv2.resize(a,(max(8,w//k),max(8,h//k)),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.GaussianBlur(q,(0,0),s/k),(w,h),interpolation=cv2.INTER_CUBIC)
IN=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]],"f4")
OUT=np.linalg.inv(IN).astype("f4")
def film(c,punch=1.32,sat=1.18):
    c=np.maximum(c@IN.T,1e-10);x=np.clip((np.log2(c)+12.47393)/(4.026069+12.47393),0,1);x2=x*x;x4=x2*x2
    y=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
    y=np.maximum(y,0)**punch;l=(y@np.array([.2126,.7152,.0722],"f4"))[...,None];y=l+(y-l)*sat;y=np.maximum(y@OUT.T,0);return np.clip(y,0,1)  # already display-encoded (2.2)
def rain(rgb,seed,k):
    """Falling rain, bright only where there is light behind or around it."""
    h,w=rgb.shape[:2];s=max(w,h)/1920;r=np.random.default_rng(seed+500);L=blur(np.minimum(rgb,3),46*s)+.25*blur(np.minimum(rgb,3),9*s);o=np.zeros((h,w),"f4")
    for n,l,wd,a in((9e-4,26,.55,.55),(2.6e-4,58,.8,.9),(3.5e-5,130,1.35,1.0)):
        p=(r.random((h,w))<n/s/s).astype("f4")*r.uniform(.4,1,(h,w)).astype("f4");l=int(l*s)|1;K=np.zeros((l,l),"f4");cv2.line(K,(l//2+int(l*.07),0),(l//2-int(l*.07),l-1),1,1,cv2.LINE_AA);p=cv2.filter2D(p,-1,K,borderType=cv2.BORDER_CONSTANT);o+=cv2.GaussianBlur(p,(0,0),max(.45,wd*s))*a*wd*2.2
    return rgb+(o*k)[...,None]*(L*.55+np.array([.006,.010,.011],"f4"))
def grade(rgb,d,meta,lights,exp=1.22,air=.028,seed=0,dawn=False,bloom=1.0,wet=0.0):
    h,w=d.shape;s=w/1920 if w>h else w/1080
    rgb=np.minimum(np.nan_to_num(rgb),60);
    if lights and air>0:rgb=rgb+airlight(d,meta["m"],lights,meta["fov"],air)
    if wet>0:rgb=rain(rgb,seed,wet)
    b=np.zeros_like(rgb)
    for r,k,t in((2.2,.055,(1,1,1)),(7,.040,(1,.96,.92)),(24,.034,(1,.93,.86)),(80,.026,(1,.92,.86)),(230,.018,(.95,.96,1))):b+=blur(np.minimum(rgb,24),r*s)*k*np.array(t,"f4")*bloom
    c=(rgb*(1-.14*bloom)+b)*exp
    y,x=np.mgrid[0:h,0:w];r=np.hypot((x/w-.5)*(1 if w>h else .8),(y/h-.5)*(.75 if w>h else 1));c*=(1-.30*np.clip((r-.22)/.5,0,1)**1.8)[...,None]
    c=film(c,1.22 if dawn else 1.33,1.12 if dawn else 1.2)
    l=c.mean(-1,keepdims=True);c=c*.988+np.array([.005,.011,.0135],"f4")*(1-l)**2*(.5 if dawn else 1)   # the blacks sit a little above zero, so shapes separate
    g=np.random.default_rng(seed).normal(0,1,(h,w)).astype("f4");g=cv2.GaussianBlur(g,(0,0),.55*max(1,s));g/=g.std();c+=(g*.0034)[...,None]*(.55+.9*np.sqrt(np.clip(l,0,1)))
    return np.clip(c,0,1)
def one(a):
    p,o,lj,q,opt=a;rgb,d=read(p);meta=json.load(open(p[:-4]+".json"));lights=json.load(open(lj)) if lj and os.path.exists(lj) else []
    h,w=d.shape;f=.5/np.tan(meta["fov"]/2);x,y=np.meshgrid((np.arange(w)+.5)/w-.5,(.5-(np.arange(h)+.5)/h)*h/w)
    d=cv2.GaussianBlur(cv2.medianBlur((d*np.sqrt(1+(x*x+y*y)/f/f)).astype("f4"),3),(0,0),.7);k=meta.get("k",0);L=[l for l in lights if not l.get("move")]+meta.get("lights",[])
    im=grade(rgb,d,meta,L,seed=abs(hash(os.path.basename(p)))%9999,**opt);im=(im*255+np.random.default_rng(1).random(im.shape)-.5).round().clip(0,255).astype("u1")
    if o.endswith("webp"):
        from PIL import Image;Image.fromarray(im).save(o,quality=q,method=5)
    else:cv2.imwrite(o,im[...,::-1])
    return o
if __name__=="__main__":
    A=[a for a in sys.argv[1:] if not a.startswith("--")];src,dst,lj=A[:3];q=int(A[3]) if len(A)>3 else 80;names=A[4:] or sorted(f[:-4] for f in os.listdir(src) if f.endswith(".exr"));os.makedirs(dst,exist_ok=True)
    opt={}
    for a in sys.argv[1:]:
        if a=="--dawn":opt["dawn"]=True
        for k in("exp","air","bloom","wet"):
            if a.startswith(f"--{k}="):opt[k]=float(a.split("=")[1])
    ext="png" if "--png" in sys.argv else "webp"
    J=[(f"{src}/{n}.exr",f"{dst}/{n}.{ext}",lj,q,opt) for n in names]
    if len(J)<2:[print(one(j)) for j in J]
    else:
        with Pool(int(os.environ.get("JOBS","2"))) as p:
            for o in p.map(one,J):print(o,flush=True)
