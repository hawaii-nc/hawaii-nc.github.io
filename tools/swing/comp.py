# sky, haze, shafts, Cheeks and the grade: comp.py fmt platedir herodir outdir frames [workers] [scale]
import sys,os;sys.path.insert(0,'/root/w/lib');import numpy as np,cv2;from path import *
def rd(p):
    import OpenImageIO as oi;i=oi.ImageInput.open(p)
    if not i:raise IOError(p)
    R={}
    s=0
    while i.seek_subimage(s,0):
        sp=i.spec();a=i.read_image(s,0,0,sp.nchannels,oi.FLOAT);pre=sp.getattribute('name') or ''
        for k,n in enumerate(sp.channelnames):R[(pre+'.' if pre and '.' not in n else '')+n]=a[...,k]
        s+=1
    i.close();return R
def pick(R,t):
    for k in R:
        if k.endswith(t):return R[k]
    raise KeyError(t+str(list(R)))
_n=np.random.default_rng(9).normal(0,1,(256,256)).astype(np.float32)
def fb(u,v,o=5):
    s=0;a=1.
    for k in range(o):s=s+a*cv2.remap(_n,((u*2**k+17*k)%255).astype(np.float32),((v*2**k+31*k)%255).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP);a*=.55
    return s
AZ,EL=np.radians(100),np.radians(42);SUN=np.array([np.sin(AZ)*np.cos(EL),np.cos(AZ)*np.cos(EL),np.sin(EL)],np.float32)
def rays(f,fmt,w,h):
    q=pose(f,fmt);r,u,b=basis(q);sw=36. if fmt=='d' else 20.25;x=((np.arange(w)+.5)/w-.5)*sw/q['lens'];y=-((np.arange(h)+.5)/h-.5)*sw*h/w/q['lens'];d=(x[None,:,None]*r+y[:,None,None]*u-b).astype(np.float32);return d/np.linalg.norm(d,axis=-1,keepdims=True),q
HZ=np.float32([.66,.80,.96])*.86
def sky(d):
    e=np.clip(d[...,2],0,1);t=e**.52;zen=np.float32([.026,.105,.365]);mid=np.float32([.115,.285,.66]);c=np.where(t[...,None]<.42,HZ+(mid-HZ)*(t[...,None]/.42)**.80,mid+(zen-mid)*np.clip((t[...,None]-.42)/.58,0,1)**.8)
    cs=(d*SUN).sum(-1);g=np.clip(cs,0,1);c=c+np.float32([1.,.93,.82])*((g**9)*.22+(g**70)*.45)[...,None]
    # thin, high cirrus combed by the wind
    z=np.maximum(d[...,2],.03);u=d[...,0]/z;v=d[...,1]/z;m=fb(u*.50+11,v*.55+5,4);n=fb(u*1.3+v*.5+m*.35+40,v*2.4-u*.7+m*.35+90,6);k=np.clip(n*.12+m*.30-.16,0,1)**1.5*np.clip((d[...,2]-.03)/.15,0,1)*.34;return c*(1-k[...,None])+np.float32([.93,.95,1.])*.95*k[...,None]
_S=None
def shafts(f,fmt,dist,w,h):
    global _S
    if _S is None:_S=np.load('/root/w/scene/sh_100_42.npy')
    d,q=rays(f,fmt,w,h);far=np.minimum(dist,900.);acc=np.zeros((h,w),np.float32);rng=np.random.default_rng(f);n=72;j=rng.random((h,w)).astype(np.float32);c=q['c'];sg=1/700.
    for i in range(n):
        a0,a1=(i/n)**1.7,((i+1)/n)**1.7;t=far*(a0+(a1-a0)*j);dt=far*(a1-a0);px=c[0]+d[...,0]*t;py=c[1]+d[...,1]*t;pz=c[2]+d[...,2]*t;H=cv2.remap(_S,((px+330)*2).astype(np.float32),((py-330)*2).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0);acc+=np.clip((pz-H)/3+.5,0,1)*np.exp(-t*sg)*dt*sg*np.exp(-np.maximum(pz,0)/130.)
    return cv2.GaussianBlur(acc,(0,0),1.6)
def agx(c):
    M=np.float32([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]]);I=np.float32([[1.19687900512017,-.0980208811401368,-.0990297440797205],[-.0528968517574562,1.15190312990417,-.0989611768448433],[-.0529716355144438,-.0980434501171241,1.15107367264116]])
    x=np.maximum(c@M.T,1e-10);x=np.clip((np.log2(x)+12.47393)/(4.026069+12.47393),0,1);x2=x*x;x4=x2*x2;y=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
    l=(y@np.float32([.2126,.7152,.0722]))[...,None];y=np.clip(l+(y-l)*1.42,0,None);y=np.clip(y,0,1)**1.24*1.03;return np.clip(y@I.T,0,1)  # display-referred (sRGB curve included)
def up(a,w,h):return a if a.shape[1]==w else cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
def bloom(c):
    l=c.max(-1,keepdims=True);b=c*np.clip((l-1.15)/1.2,0,1);b=np.minimum(b,6);h,w=c.shape[:2];s=cv2.resize(b,(w//4,h//4),interpolation=cv2.INTER_AREA);o=0
    for r,k in((2,.45),(7,.30),(22,.20),(60,.12)):o=o+k*cv2.GaussianBlur(s,(0,0),r*w/1920+.3)
    return cv2.resize(o,(w,h),interpolation=cv2.INTER_LINEAR)
def grade(c,f,w,h,exp=1.0,grain=.007):
    c=c+bloom(c)*np.float32([.55,.46,.36]);yy,xx=np.mgrid[0:h,0:w].astype(np.float32);r2=((xx/w-.5)**2+((yy/h-.5)*h/w)**2)/.32;c=c*(1-.20*np.clip(r2,0,1.4)**1.5)[...,None]*exp
    o=agx(c);l=(o@np.float32([.2126,.7152,.0722]))[...,None];o=o+np.float32([-.012,.000,.018])*(1-l)**3+np.float32([.014,.005,-.012])*l**2
    g=np.random.default_rng(1000+f).normal(0,1,(h,w)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.7);g/=g.std();return np.clip(o+(g[...,None]*grain*(1-.55*l)),0,1)
def city(f,fmt,pd,W,H):
    R=rd(f'{pd}/{f:03d}.exr');P=np.stack([pick(R,'Combined.'+k) for k in 'RGBA'],-1);mi=[k for k in R if 'Mist' in k][0];dist=np.nan_to_num(R[mi],nan=1.)*8000
    P=np.nan_to_num(up(P,W,H));dist=np.maximum(up(dist,W,H),1.);al=np.clip(P[...,3:],0,1);d,_=rays(f,fmt,W,H);T=np.exp(-dist[...,None]/1000*np.float32([.048,.062,.090]));hz=HZ*np.float32([.86,.93,1.0]);c=np.maximum(P[...,:3],0)*T+hz*(1-T)*al
    ws,hs=W//4,H//4;s=shafts(f,fmt,np.where(al[...,0]>.5,dist,900.)[2::4,2::4][:hs,:ws].copy(),ws,hs);s=cv2.resize(s,(W,H),interpolation=cv2.INTER_CUBIC);cs=np.clip((d*SUN).sum(-1),-1,1);ph=.55+.75*np.clip(cs*.5+.5,0,1)**2
    return c+sky(d)*(1-al)+(np.float32([1.,.90,.74])*.22)*(s*ph)[...,None]*(.35+.65*al)
def one(a):
    f,fmt,pd,hd,od,sc=a;W,H=(1920,1080) if fmt=='d' else (900,1600);W,H=int(W*sc),int(H*sc);c=city(f,fmt,pd,W,H)
    if hd and os.path.exists(f'{hd}/{f:03d}.exr'):
        R=rd(f'{hd}/{f:03d}.exr');h=np.nan_to_num(up(np.stack([pick(R,k) for k in 'RGBA'],-1),W,H));A=np.clip(h[...,3:],0,1);wrap=cv2.GaussianBlur(c*(1-A),(0,0),6*sc);c=c*(1-A)+np.maximum(h[...,:3],0)+wrap*A*(1-cv2.GaussianBlur(A[...,0],(0,0),6*sc)[...,None])*.35*np.minimum(1,1/(c.max()+1e-3)*3)
    o=grade(c,f,W,H,exp=float(np.interp(f,[0,30,42,48,64,76,90,120],[1.05,1.08,1.35,1.45,1.42,1.2,1.05,1.05])));cv2.imwrite(f'{od}/{f:03d}.png',(o[...,::-1]*255+.5).astype(np.uint8));return f
if __name__=='__main__':
    fmt,pd,hd,od=sys.argv[1:5];fr=sum([list(range(*(lambda q,s:(int(q[0]),int(q[1])+1,s))(x.split(':')[0].split('-'),int((x.split(':')+[1])[1])))) if '-' in x else [int(x)] for x in sys.argv[5].split(',')],[]);w=int(sys.argv[6]) if len(sys.argv)>6 else 2;sc=float(sys.argv[7]) if len(sys.argv)>7 else 1.;os.makedirs(od,exist_ok=True);fr=[f for f in fr if os.path.exists(f'{pd}/{f:03d}.exr')];cv2.setNumThreads(2)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(w) as e:print(list(e.map(one,[(f,fmt,pd,hd,od,sc) for f in fr])))
