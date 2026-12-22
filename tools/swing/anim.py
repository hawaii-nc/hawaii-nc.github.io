# Cheeks' performance: pose parameters by film frame, the cable, and the per-frame meshes. anim.py [workers] frames...
import sys;sys.path.insert(0,'/root/w/lib');import numpy as np,os
from path import *;import cheeks as ck
SIT=dict(ck.SIT);BASE={**ck.REST,**SIT,'root':(0,0,0),'wup':(.5,-.3,1.)}
def P(**k):return {**BASE,**k}
a=lambda f:np.degrees(ang(f))
UP=dict(hr=(.34,.20,1.40),er=(1,-.3,.1),wup=(.9,.1,.3),grip=.9)
KEYS=[
 (0,P(head=(-2,20,6))),
 (7,P(spine=(-18,0,0),chest=(-17,0,0),head=(-10,18,8),earl=1.)),
 (13,P(spine=(-13,0,0),chest=(-9,0,0),head=(4,8,3),earl=.9)),
 (17,P(root=(-6,2,0),spine=(-20,0,0),chest=(-10,0,0),head=(8,4,0),hl=(-.44,.02,.16),hr=(.46,.0,.16),earl=.85)),
 (21,P(root=(-44,3,1),spine=(-10,0,0),chest=(-4,0,0),head=(22,2,0),hl=(-.60,.10,.55),hr=(.58,.22,.62),fl=(-.22,.40,-.10),fr=(.22,.30,-.12),earl=.6,earr=.3,wind=(0,-.3,-.1))),
 (25,P(root=(-92,4,3),spine=(4,0,0),chest=(6,0,0),head=(34,0,0),hl=(-.80,.10,.95),hr=(.56,.34,1.12),fl=(-.24,.10,-.06),fr=(.24,-.10,-.03),kl=(-.2,1,.2),kr=(.2,1,.2),er=(1,-.3,.1),wup=(.9,.1,.3),earl=.45,earr=.45,claw=0,grip=.7,wind=(0,-.7,-.3))),
 (30,P(root=(-98,5,5),spine=(6,0,0),chest=(8,0,0),head=(40,0,0),hl=(-.86,.05,.92),fl=(-.28,-.10,-.02),fr=(.25,.05,-.06),kl=(-.2,1,.2),kr=(.2,1,.2),earl=.45,earr=.5,claw=0,wind=(0,-.8,-.4),**UP)),
 (36,P(root=(-58,3,-5),spine=(4,0,0),chest=(8,0,6),head=(30,0,0),hl=(-.78,-.05,.72),fl=(-.26,-.28,.00),fr=(.22,-.34,-.02),kl=(-.2,1,.2),kr=(.2,1,.2),earl=.5,earr=.5,claw=0,wind=(0,-.8,-.4),**UP)),
 (42,P(root=(-48,1,-6),spine=(2,0,0),chest=(6,0,8),head=(28,4,0),hl=(-.74,-.10,.66),fl=(-.24,-.40,.06),fr=(.20,-.30,-.02),kl=(-.2,1,.2),kr=(.2,1,.2),earl=.5,earr=.45,claw=0,wind=(0,-.9,-.3),**UP)),
 (51,P(root=(-27,0,-2),spine=(0,0,0),chest=(4,0,8),head=(20,6,0),hl=(-.72,.0,.60),fl=(-.22,-.42,.08),fr=(.20,-.22,.00),kl=(-.2,1,.2),kr=(.2,1,.2),earl=.55,earr=.45,claw=0,wind=(0,-1.,-.2),**UP)),
 (60,P(root=(-9,0,4),spine=(-2,0,0),chest=(2,0,8),head=(8,0,0),hl=(-.70,.12,.62),fl=(-.24,-.36,.04),fr=(.20,-.06,-.06),kl=(-.2,1,.2),kr=(.2,1,.2),earl=.55,earr=.45,claw=0,wind=(0,-1.,-.1),**UP)),
 (70,P(root=(16,0,6),spine=(-6,0,0),chest=(0,0,6),head=(4,0,0),hl=(-.66,.26,.70),fl=(-.24,.20,-.06),fr=(.22,.42,.02),kl=(-.2,1,.6),kr=(.2,1,.6),earl=.6,earr=.4,claw=0,wind=(0,-.9,-.3),**UP)),
 (80,P(root=(30,0,2),spine=(-2,0,0),chest=(6,0,4),head=(2,0,0),hl=(-.72,.24,.80),fl=(-.24,.36,-.06),fr=(.22,.16,-.12),kl=(-.2,1,.5),kr=(.2,1,.5),earl=.6,earr=.4,claw=0,wind=(0,-.8,-.4),**UP)),
 (88,P(root=(16,4,-3),spine=(6,0,0),chest=(10,0,0),head=(0,8,0),hl=(-.88,.10,1.02),hr=(.80,.16,1.12),er=(1,-.3,-.2),wup=(.6,.0,1.),fl=(-.28,.14,-.10),fr=(.24,-.10,-.06),kl=(-.2,1,.4),kr=(.2,1,.4),grip=.35,earl=.45,earr=.3,claw=0,wind=(0,-.45,-.35))),
 (97,P(root=(2,8,-5),spine=(6,0,0),chest=(8,0,0),head=(-2,30,2),hl=(-.92,.08,.90),hr=(.86,.10,1.02),er=(1,-.3,-.4),wup=(.4,.0,1.),fl=(-.27,.10,-.08),fr=(.24,-.22,-.02),kl=(-.2,1,.4),kr=(.2,1,.4),grip=.25,earl=.35,earr=.15,claw=1,wind=(0,-.15,-.1))),
 (108,P(root=(-5,12,-6),spine=(3,0,0),chest=(5,0,0),head=(1,58,4),hl=(-.92,.10,.82),hr=(.88,.08,.90),er=(1,-.3,-.5),wup=(.3,.0,1.),fl=(-.27,.16,-.06),fr=(.24,-.18,-.02),kl=(-.2,1,.4),kr=(.2,1,.4),grip=.25,earl=.30,earr=.06,claw=1,wind=(0,.0,.1))),
 (120,P(root=(-7,14,-7),spine=(2,0,0),chest=(4,0,0),head=(4,62,5),hl=(-.91,.12,.78),hr=(.88,.10,.84),er=(1,-.3,-.5),wup=(.3,.0,1.),fl=(-.27,.18,-.05),fr=(.24,-.12,-.03),kl=(-.2,1,.4),kr=(.2,1,.4),grip=.25,earl=.30,earr=.05,claw=1,wind=(0,.05,.12)))]
def pose_at(f):
    ks=[k for k,_ in KEYS];o={}
    for n in KEYS[0][1]:
        v=[np.atleast_1d(np.asarray(p[n],float)) for _,p in KEYS]
        o[n]=pch(f,ks,np.array(v)) if n!='claw' else np.array([1. if f<25 or f>=95 else 0.])
        if len(o[n])==1:o[n]=float(o[n][0])
    return o
def cable(f,s):
    """points (m, relative to hero(f)) of the cable, or None; claw end too"""
    ex=s['exit']*.1;d0=s['exdir'];T=PIV-hero(f)
    if f<25 or f>=95:return None
    if f<36: # fired: runs out, then loses its slack
        k=ss(25,31.5,f);L_=np.linalg.norm(T-ex);end=ex+(T-ex)*max(.0006,k**2.2);sag=(1-ss(30,36,f))*.10*np.linalg.norm(end-ex);t=np.r_[np.linspace(0,1,40)**3.2,np.linspace(0,1,60)];t=np.unique(t);c=ex+(end-ex)*t[:,None]+np.array([0,0,-1.])*(4*t*(1-t))[:,None]*sag;l=min(.25,np.linalg.norm(end-ex)*.3);w=np.exp(-(t*np.linalg.norm(end-ex))/max(l,1e-3))[:,None];return c+(d0-U3(end-ex))*w*l*t[:,None],end
    if f<=K['rel']:t=np.r_[np.linspace(0,1,40)**3.2,np.linspace(0,1,30)];t=np.unique(t);return ex+(T-ex)*t[:,None],T
    k=(f-K['rel'])/(95-K['rel']);L_=3.2*(1-k)**1.6+.03;t=np.linspace(0,1,70);dr=U3(np.array([.25,-.55+.3*k,.65-.35*k]));wv=.16*L_*np.sin(t*6.5+f*.9)*t;return ex+dr*(t*L_)[:,None]+np.stack([wv*.7,0*t,wv],1)+np.array([0,0,-.25])*(t**2*L_)[:,None],None
def U3(v):return v/np.linalg.norm(v)
def make(f):
    out=f'/root/w/scene/ck/{f:03d}.npz'
    if os.path.exists(out):return f
    P_=pose_at(f);H=P_.copy();parts,h,s=ck.build(H,fur=100000);c=cable(f,s);d={f'{k}|{a}':x for k,v in parts.items() for a,x in {'v':v[0],'f':v[1],**{'@'+q:w for q,w in v[2].items()}}.items()};d.update(H=h[0],HC=h[1],HR=h[2],exit=s['exit'],exdir=s['exdir'],hc=s['hc'],Rh=s['Rh'])
    if c is not None:
        d['cable_pts']=c[0]
        if c[1] is None or f<32:e=c[0][-1];u=U3(c[0][-1]-c[0][-4]);B=ck.Bag();ck.claw(B,np.zeros(3),ck.frame(u),1.);q=B.out();[d.update({f'{k}|v':np.r_[d[f'{k}|v'],(v[0]+e*10).astype(np.float32)],f'{k}|f':np.r_[d[f'{k}|f'],v[1]+len(d[f'{k}|v'])],**{f'{k}|@{x}':np.r_[d[f'{k}|@{x}'],np.zeros((len(v[0]),)+d[f'{k}|@{x}'].shape[1:],np.float32)] for x in [y.split('@')[1] for y in d if y.startswith(k+'|@')]}}) for k,v in q.items()]
    np.savez(out+'.tmp.npz',**d);os.replace(out+'.tmp.npz',out);return f
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs('/root/w/scene/ck',exist_ok=True);w=int(sys.argv[1]);fr=sum([list(range(*(lambda q,s:(int(q[0]),int(q[1])+1,s))(x.split(':')[0].split('-'),int((x.split(':')+[1])[1])))) if '-' in x else [int(x)] for x in sys.argv[2].split(',')],[])
    with ProcessPoolExecutor(w) as e:print('built',list(e.map(make,fr)))
