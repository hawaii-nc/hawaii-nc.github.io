"""Lens and film: puts the layers together in linear light, adds glare from real sun brightness, exposes, tone-maps, adds grain."""
import numpy as np,scipy.fft as F
from scipy.ndimage import gaussian_filter as gf
f4=np.float32
def stars(W,H,fwd,up,tanw,seed=5,mag=9.2):
    """A steady sky of real-looking magnitudes and star colours, with a faint uneven band, drawn as small soft points."""
    r=np.random.default_rng(seed);n=72000;m=mag-np.log10(1/np.maximum(r.random(n),1e-9))/.50;m=np.clip(m,-.4,99)
    z=r.uniform(-1,1,n);a=r.uniform(0,2*np.pi,n);q=np.sqrt(1-z*z);p=np.stack([q*np.cos(a),q*np.sin(a),z],1)
    nb=46000;b=np.stack([np.cos(a2:=r.uniform(0,2*np.pi,nb)),np.sin(a2),r.standard_normal(nb)*.13*(1+.6*np.sin(a2*2+1))],1);t=np.radians(58);Rx=np.array([[1,0,0],[0,np.cos(t),-np.sin(t)],[0,np.sin(t),np.cos(t)]]);b=b@Rx.T;b/=np.linalg.norm(b,axis=1)[:,None]
    clump=np.sin(b[:,0]*5+2)*np.sin(b[:,1]*7)+np.sin(b[:,2]*11+b[:,0]*9);k=clump+r.standard_normal(nb)*.6>0;b=b[k];p=np.concatenate([p,b]);m=np.concatenate([m,r.uniform(8.3,10.6,len(b))])
    fl=10**(-.4*(m-4));T=np.clip(r.normal(.45,.28,len(p)),0,1)[:,None];col=np.array([1,.70,.46])*(1-T)+np.array([.66,.80,1.])*T
    f=np.array(fwd,float);f/=np.linalg.norm(f);R=np.cross(f,up);R/=np.linalg.norm(R);U=np.cross(R,f);d=p@f;ok=d>.2;p,d,fl,col=p[ok],d[ok],fl[ok],col[ok]
    x=(p@R/d/tanw+1)*W/2-.5;y=(H-(p@U/d/tanw)*W)/2-.5;ok=(x>2)&(x<W-4)&(y>2)&(y<H-4);x,y,fl,col=x[ok],y[ok],fl[ok],col[ok]
    im=np.zeros((H,W,3),f4);sg=.62*W/1920+.12 if W>=H else .62
    ix,iy=np.floor(x).astype(int),np.floor(y).astype(int)
    for j in range(-1,3):
        for i in range(-1,3):
            w=np.exp(-((ix+i-x)**2+(iy+j-y)**2)/(2*sg*sg))/(2*np.pi*sg*sg);np.add.at(im,(iy+j,ix+i),(w*fl)[:,None]*col)
    return im
A=np.array([[.856627153,.0951212405,.0482516061],[.137318973,.761241991,.101439036],[.111898213,.0767994186,.811302368]],f4)
B=np.array([[1.12710058,-.110606643,-.0164939387],[-.141329763,1.1578237,-.0164939387],[-.141329763,-.110606643,1.25193641]],f4)
def tone(c,contrast=1.12,sat=1.22):
    c=np.maximum(c@A.T,1e-10);x=np.clip((np.log2(c)+12.47393)/(12.47393+4.026069),0,1);x2=x*x;x4=x2*x2
    y=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
    y=np.clip(y,0,1);p=.42;y=np.where(y<p,p*(y/p)**contrast,1-(1-p)*((1-y)/(1-p))**(1+(contrast-1)*.35));l=(y@np.array([.2126,.7152,.0722],f4))[...,None];y=l+(y-l)*sat
    return np.clip(y@B.T,0,1).astype(f4)  # already display-encoded
def glare(c,W,H,amt=1.):
    """Point spread of a good coated lens: a tight core, a long faint skirt and a barely visible six-blade star."""
    d=2 if W*H>9e5 else 1;h,w=c.shape[0]//d,c.shape[1]//d;s=c[:h*d,:w*d].reshape(h,d,w,d,3).mean((1,3));u=max(w,h)/960
    ph,pw=F.next_fast_len(h*2),F.next_fast_len(w*2);y=np.minimum(np.arange(ph),ph-np.arange(ph))[:,None].astype(f4);x=np.minimum(np.arange(pw),pw-np.arange(pw))[None].astype(f4);r=np.sqrt(x*x+y*y)/u
    out=np.zeros_like(s)
    sx=np.where(np.arange(pw)<pw/2,np.arange(pw),np.arange(pw)-pw)[None];sy=np.where(np.arange(ph)<ph/2,np.arange(ph),np.arange(ph)-ph)[:,None];th=np.arctan2(sy,sx)+.31
    spike=(np.abs(np.cos(3*th))**2600)*np.exp(-r/70)/(1+r*.16)
    for i,(k1,k2,k3) in enumerate([(1.0,1.0,1.0),(1.,.95,.90),(1.05,.94,.86)]):
        p=k1*.030*np.exp(-(r/2.6)**2)/(np.pi*2.6**2)+k2*.0056/(2*np.pi)*14*(r*r+14**2)**-1.5+k3*.0006/(2*np.pi)*80*(r*r+80**2)**-1.5+.00005*spike/60;p=p/(u*u)
        out[...,i]=F.irfft2(F.rfft2(s[...,i],(ph,pw),workers=4)*F.rfft2(p.astype(f4),workers=4),(ph,pw),workers=4)[:h,:w]
    import cv2;return cv2.resize(out,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_LINEAR)*amt
def finish(lin,exp,seed=0,gl=1.,vig=.16,grain=.0075,lift=(.0060,.0068,.0098),sat=1.22,contrast=1.12):
    H,W=lin.shape[:2];c=np.minimum(lin,9000)+glare(lin,W,H,gl);y,x=np.mgrid[0:H,0:W].astype(f4);r=((x/W-.5)**2*(W/H)**.5*1.4+(y/H-.5)**2*(H/W)**.5*1.4)*2;c=c*(1-vig*np.clip(r,0,1.3)[...,None])*exp
    o=tone(c,contrast,sat);n=np.random.default_rng(seed);g=gf(n.standard_normal((H,W)).astype(f4),.55);g/=g.std();l=o.mean(-1,keepdims=True);o=o+g[...,None]*grain*(.25+1.5*np.sqrt(np.clip(l,0,1))*(1-l*.8));li=np.array(lift,f4);o=li+o*(1-li)
    return np.clip(o,0,1)
