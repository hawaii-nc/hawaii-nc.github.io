"""Puts the far scene, the near scene, ring dust and the lens together."""
import numpy as np,OpenEXR,os
from scipy.special import erf
import grade
f4=np.float32
def exr(p):
    with OpenEXR.File(p) as f:
        ch=f.parts[0].channels if len(f.parts)==1 else {k:v for q in f.parts for k,v in q.channels.items()}
        rgba=z=None
        for k,c in ch.items():
            if k.endswith("Combined") or k.endswith("Combined.RGBA"):rgba=c.pixels
            elif k.endswith("Combined.R"):rgba=np.stack([ch[k[:-1]+x].pixels for x in "RGBA"],-1)
            elif "Depth" in k:z=c.pixels
    return rgba.astype(f4),z.reshape(z.shape[0],z.shape[1],-1)[...,0].astype(f4)
def writexr(p,a):OpenEXR.File({"compression":OpenEXR.ZIP_COMPRESSION,"type":OpenEXR.scanlineimage},{"RGB":a.astype(np.float16)}).write(p)
hg=lambda c,g:(1-g*g)/(4*np.pi*(1+g*g-2*g*c)**1.5)
_D=None
def dust():
    global _D
    if _D is None:
        r=np.random.default_rng(9);n=520000;d=260*r.random(n)**.62;a=r.uniform(-1.05,.92,n);p=np.stack([d*np.cos(a),d*np.sin(a),r.standard_normal(n)*8.5],1);m=90000;q=np.stack([r.uniform(-150,190,m),r.uniform(-120,120,m),r.standard_normal(m)*9],1);p=np.concatenate([p,q]);_D=(p,.0018/np.maximum(r.random(len(p)),.004)**.62)
    return _D
def frame(st,far,near,lt,out=None,seed=0,**k):
    H,W=far.shape[:2];rgba,z=near;a=rgba[...,3:4];c=far[...,:3]+far[...,3:6]+grade.stars(W,H,st["fwd"],st["up"],st["tanw"])*far[...,6:]*st["stars"];c=c*(1-a)+rgba[...,:3]
    if abs(st["h"])<900:
        F,U,Q=[np.array(st[n],float) for n in("fwd","up","right")];tw=st["tanw"];x=((np.arange(W)+.5)/W*2-1)*tw;y=(H-2*(np.arange(H)+.5))/W*tw;D=F+Q*x[None,:,None]+U*y[:,None,None];L=np.linalg.norm(D,axis=-1);D/=L[...,None];Zd=np.minimum(np.where(z>1e8,1e9,z)*L,4000.)
        sA,sB=np.array(st["suna"]),np.array(st["sunb"]);eA=np.array(st["cola"])*lt[0];eB=np.array(st["colb"])*lt[1];h=st["h"]
        def col(cs,e,g1=.86,g2=.35):return (.62*hg(cs,g1)+.38*hg(cs,g2))[...,None]*e*np.pi
        # haze of unresolved ice dust: a soft slab, brightest toward the suns
        sg=10.;dz=D[...,2];dz=np.where(np.abs(dz)<1e-5,1e-5,dz);col_=np.abs((erf((h+Zd*dz)/(sg*2**.5))-erf(h/(sg*2**.5)))*sg*(np.pi/2)**.5/dz);od=col_*.00020;f=1-np.exp(-od);c=c*(1-f*.55)[...,None]+(f[...,None]*(col(D@sA,eA)+col(D@sB,eB))*.62).astype(f4)
        # separate grains, each a point of light with true parallax, hidden by whatever is in front
        p,s=dust();q=p-np.array([st["drift"][0],st["drift"][1],h]);
        if abs(h)<120:
            d=q@F;ok=d>1.2;q,d,s=q[ok],d[ok],s[ok];X=(q@Q/d/tw+1)*W/2-.5;Y=(H-(q@U)/d/tw*W)/2-.5;ok=(X>3)&(X<W-5)&(Y>3)&(Y<H-5);q,d,s,X,Y=q[ok],d[ok],s[ok],X[ok],Y[ok];r=np.linalg.norm(q,axis=1);ix,iy=np.floor(X).astype(int),np.floor(Y).astype(int);v=np.where(z>1e8,1e9,z)[iy,ix]>d;q,d,s,X,Y,r,ix,iy=[t[v] for t in(q,d,s,X,Y,r,ix,iy)]
            pa=2*tw/W;px=s/(r*pa);rg=np.random.default_rng(1000+seed);fl=np.pi*np.minimum(px,1.5)**2*.95*np.clip((r-7)/22,0,1);w=q/r[:,None];e=col(w@sA,eA,.84,.12)+col(w@sB,eB,.84,.12);gl=rg.random(len(px))**110*24;e=e*(1+gl)[:,None];sz=np.clip(px*.7,.50,1.5);im=np.zeros((H,W,3),f4) # a few facets catch a sun and flash
            for j in range(-5,7):
                for i in range(-5,7):
                    d2=(ix+i-X)**2+(iy+j-Y)**2;g=np.exp(-d2/(2*sz*sz))/(2*np.pi*sz*sz);k2=(g*fl>3e-5)&(d2<27)
                    if k2.any():np.add.at(im,(np.clip(iy+j,0,H-1)[k2],np.clip(ix+i,0,W-1)[k2]),((g*fl)[:,None]*e)[k2])
            c=c+im
    return grade.finish(c.astype(f4),st["exp"],seed=seed,**k)
