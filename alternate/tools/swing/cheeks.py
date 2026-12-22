# Cheeks: a golden hamster in his own flight suit. Everything is built per pose from distance fields. Units: decimetres (he is about 1.6 tall).
# Local frame: +x his right... facing +y, z up. build(pose) -> dict of parts {name:(verts,faces,attrs)} and hair curves.
import sys;sys.path.insert(0,'/root/w/lib')
import numpy as np
from sdf import *
from scipy.ndimage import map_coordinates
def Rx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def E(p,y=0,r=0):return Rz(np.radians(y))@Rx(np.radians(p))@Ry(np.radians(r)) # pitch, yaw, roll
def U(v):v=np.asarray(v,float);return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
_ng=np.random.default_rng(42).normal(0,1,(48,48,48)).astype(np.float32)
def noise(q,o=2):
    s=0;a=1.
    for k in range(o):s=s+a*map_coordinates(_ng,[(q[...,i]*2**k+7.3*i)%48 for i in range(3)],order=1,mode='wrap');a*=.5
    return s
REST=dict(root=(0,0,0),pel=(0,0,0),spine=(-8,0,0),chest=(-6,0,0),head=(0,0,0),hl=(-.46,.22,.62),hr=(.46,.22,.62),fl=(-.24,.55,.14),fr=(.24,.55,.14),el=(-1,-.4,-.6),er=(1,-.4,-.6),kl=(-.3,.6,1.),kr=(.3,.6,1.),tl=0,tr=0,earl=0.,earr=0.,claw=0,sad=1.,blink=0.,wind=(0,0,0),grip=.6,lid=.12)
def ik(a,t,l1,l2,pole):
    d=t-a;L_=np.linalg.norm(d);L_=min(L_,(l1+l2)*.999);u=d/np.linalg.norm(d);x=(l1*l1-l2*l2+L_*L_)/(2*L_);h=np.sqrt(max(l1*l1-x*x,1e-6));p=np.asarray(pole,float);p=p-(p@u)*u;p/=np.linalg.norm(p)+1e-9;return a+u*x+p*h,a+u*L_
def skel(P):
    P={**REST,**P};s={'P':P};Rr=E(*P['root']);s['Rp']=Rr@E(*P['pel']);s['pel']=np.array([0,0,.42]);s['Rc']=s['Rp']@E(*P['spine']);s['chest']=s['pel']+s['Rc']@np.array([0,.0,.36]);s['Rk']=s['Rc']@E(*P['chest']);s['neck']=s['chest']+s['Rk']@np.array([0,.03,.27]);s['Rh']=s['Rk']@E(*P['head']);s['hc']=s['neck']+s['Rh']@np.array([0,.07,.24])
    s['sl']=s['chest']+s['Rk']@np.array([-.30,.02,.10]);s['sr']=s['chest']+s['Rk']@np.array([.30,.02,.10])
    # hand targets are in the root frame
    T_=lambda v:s['pel']+Rr@(np.array(v,float)-[0,0,.42]);s['elL'],s['wL']=ik(s['sl'],T_(P['hl']),.26,.25,Rr@np.array(P['el'],float));s['elR'],s['wR']=ik(s['sr'],T_(P['hr']),.26,.25,Rr@np.array(P['er'],float))
    s['pL']=s['pel']+s['Rp']@np.array([-.20,.08,-.16]);s['pR']=s['pel']+s['Rp']@np.array([.20,.08,-.16]);s['knL'],s['aL']=ik(s['pL'],T_(P['fl']),.27,.25,Rr@np.array(P['kl'],float));s['knR'],s['aR']=ik(s['pR'],T_(P['fr']),.27,.25,Rr@np.array(P['kr'],float));s['Rr']=Rr;return s
def torso(p,s):
    a=ell((p-s['pel'])@s['Rp'],(0,0,0),(.415,.385,.40));b=ell((p-s['chest'])@s['Rk'],(0,0,-.02),(.355,.315,.36));c=cap(p,s['chest'],s['neck'],.27,.215);return smin(smin(a,b,.22),c,.10)
LIMB=dict(armL=('sl','elL','wL',.150,.122,.100),armR=('sr','elR','wR',.150,.122,.100),legL=('pL','knL','aL',.215,.170,.130),legR=('pR','knR','aR',.215,.170,.130))
def limb(p,s,k):
    a,b,c,r0,r1,r2=LIMB[k];return smin(cap(p,s[a],s[b],r0,r1),cap(p,s[b],s[c],r1,r2),.05)
def suit0(p,s):
    f=torso(p,s)
    for k in LIMB:f=smin(f,limb(p,s,k),.085 if k[0]=='a' else .11)
    return f
def folds(p,s):
    """cloth: compression folds gathered where the limbs bend, looser drape elsewhere"""
    o=np.zeros(p.shape[:-1],np.float32)
    for k,(a,b,c,r0,r1,r2) in LIMB.items():
        A,B,C=s[a],s[b],s[c]
        for q0,q1,jt in((A,B,1),(B,C,0)):
            d=q1-q0;L_=np.linalg.norm(d);u=d/L_;t=(p-q0)@u;r=p-q0-t[...,None]*u;w=np.exp(-np.maximum(L(r)-r0*.9,0)/.03)*np.clip((t+.06)/.06,0,1)*np.clip((L_+.06-t)/.06,0,1);tt=t/L_;amp=.35+1.1*np.exp(-((tt-jt)/.38)**2)+.9*np.exp(-((tt-1)/.18)**2)*(jt==0)
            n=noise(np.stack([t*17+noise(r*9,1)*.7,r@U(np.cross(u,[.3,.2,1.]))*7,r@U(np.cross(u,[1.,.2,.1]))*7],-1),1);o+=w*amp*(.5-np.abs(n))*.0145
    q=(p-s['pel'])@s['Rp'];w=np.exp(-((q[...,2]-.16)/.16)**2);o+=w*(.5-np.abs(noise(np.stack([q[...,0]*4,q[...,1]*4,q[...,2]*15+noise(q*4,1)*.8],-1),1)))*.017;o+=noise(p*6+3,2)*.0032;return o
def field(s,fn,lo,hi,h,disp=None,band=.05):
    p,_=grid(lo,hi,h*2);cs=fn(p,s);import scipy.ndimage as nd
    n=[2*(m-1)+1 for m in cs.shape];f=nd.zoom(cs,[a/b for a,b in zip(n,cs.shape)],order=1,grid_mode=False,mode='nearest').astype(np.float32);m=np.abs(f)<band;i=np.argwhere(m);q=(np.array(lo,np.float32)+i*h).astype(np.float32);v=fn(q,s)
    if disp:v=v-disp(q,s)
    f[m]=v;return mc(f,lo,h)
def proj(fn,p,s,it=6):
    p=np.asarray(p,np.float32).copy();e=.004
    for _ in range(it):
        d=fn(p,s);g=np.stack([fn(p+np.eye(3,dtype=np.float32)[i]*e,s)-fn(p-np.eye(3,dtype=np.float32)[i]*e,s) for i in range(3)],-1);g=U(g);p=p-d[...,None]*g*.9
    return p,g
def full(p,s):return suit0(p,s)-folds(p,s)
# ---------- small builders
def tube(pts,r,n=8,closed=False):
    pts=np.asarray(pts,float);m=len(pts);t=np.gradient(pts,axis=0) if not closed else np.roll(pts,-1,0)-np.roll(pts,1,0);t=U(t);u=np.zeros_like(pts);a=np.cross(t[0],[.31,.2,.93]);a/=np.linalg.norm(a)
    for i in range(m):a=a-(a@t[i])*t[i];a/=np.linalg.norm(a);u[i]=a
    w=np.cross(t,u);th=np.arange(n)/n*2*np.pi;r=np.broadcast_to(r,(m,))[:,None,None];v=(pts[:,None]+r*(np.cos(th)[None,:,None]*u[:,None]+np.sin(th)[None,:,None]*w[:,None])).reshape(-1,3);i,j=np.meshgrid(np.arange(m if closed else m-1),np.arange(n),indexing='ij');a_=i*n+j;b=i*n+(j+1)%n;c=((i+1)%m)*n+(j+1)%n;d=((i+1)%m)*n+j;q=np.stack([a_,b,c,d],-1).reshape(-1,4);f=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
    if not closed:k=len(v);v=np.r_[v,pts[:1],pts[-1:]];z=np.arange(n);f=np.r_[f,np.c_[np.full(n,k),(z+1)%n,z],np.c_[np.full(n,k+1),(m-1)*n+z,(m-1)*n+(z+1)%n]]
    return v,f
def ribbon(c,nr,w,t,closed=False):
    """webbing: a flat band following centre points c with surface normals nr"""
    c=np.asarray(c,float);nr=U(nr);tg=U(np.gradient(c,axis=0) if not closed else np.roll(c,-1,0)-np.roll(c,1,0));sd=U(np.cross(tg,nr));w=np.broadcast_to(w,(len(c),))[:,None]
    prof=[(-.5,0),(-.5,.7),(-.44,1),(.44,1),(.5,.7),(.5,0)];v=np.stack([c+sd*w*a+nr*t*b for a,b in prof],1).reshape(-1,3);m,n=len(c),6;i,j=np.meshgrid(np.arange(m if closed else m-1),np.arange(n),indexing='ij');q=np.stack([i*n+j,((i+1)%m)*n+j,((i+1)%m)*n+(j+1)%n,i*n+(j+1)%n],-1).reshape(-1,4);uv=np.stack([np.tile([0,.05,.1,.9,.95,1.],m),np.repeat(np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))],n)],1);return v,np.r_[q[:,[0,1,2]],q[:,[0,2,3]]],uv
def rb(R,c,b,r=.01,n=3):
    """rounded box in frame R at c"""
    m=6;g=np.linspace(-1,1,m);V=[];F=[];o=0
    for ax in range(3):
        for sg in(-1,1):
            a,b2=np.meshgrid(g,g,indexing='ij');q=np.zeros((m,m,3));q[...,ax]=sg;q[...,(ax+1)%3]=a;q[...,(ax+2)%3]=b2;V.append(q.reshape(-1,3));i,j=np.meshgrid(np.arange(m-1),np.arange(m-1),indexing='ij');k=i*m+j;f=np.stack([k,k+m,k+m+1,k+1],-1).reshape(-1,4);f=f if sg>0 else f[:,::-1];F.append(np.r_[f[:,[0,1,2]],f[:,[0,2,3]]]+o);o+=m*m
    v=np.concatenate(V);b=np.asarray(b,float);k=np.sign(v)*np.minimum(np.abs(v)*1.0,1)*b;inn=np.clip(k,-(b-r),b-r);d=k-inn;l=np.linalg.norm(d,axis=1,keepdims=True);k=inn+np.where(l>1e-9,d/np.maximum(l,1e-9)*r,d);return k@np.asarray(R).T+c,np.concatenate(F)
def cylm(R,c,r,h,n=28,r2=None,bev=.12):
    r2=r if r2 is None else r2;b=min(r,h)*bev;prof=[(0,-h),(r-b,-h),(r,-h+b),(r2,h-b),(r2-b,h),(0,h)];return lathe(R,c,prof,n)
def lathe(R,c,prof,n=32):
    t=np.arange(n)/n*2*np.pi;v=np.array([[(r*np.cos(a),r*np.sin(a),z) for a in t] for r,z in prof]).reshape(-1,3);m=len(prof);i,j=np.meshgrid(np.arange(m-1),np.arange(n),indexing='ij');q=np.stack([i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j],-1).reshape(-1,4);return v@np.asarray(R).T+c,np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
def frame(z,x=None):
    z=U(z);x=np.array([1.,0,0]) if x is None else np.asarray(x,float);x=x-(x@z)*z
    if np.linalg.norm(x)<1e-3:x=np.cross(z,[0,1.,0])
    x=U(x);return np.stack([x,np.cross(z,x),z],1)
class Bag:
    def __init__(s):s.d={}
    def add(s,m,v,f,**at):s.d.setdefault(m,[]).append((np.asarray(v,np.float32),np.asarray(f,np.int32),{k:np.asarray(a,np.float32) for k,a in at.items()}))
    def out(s):
        r={}
        for m,l in s.d.items():
            o=0;V=[];Fc=[];A={}
            keys=set().union(*[a.keys() for _,_,a in l])
            for v,f,a in l:
                V.append(v);Fc.append(f+o);o+=len(v)
                for k in keys:A.setdefault(k,[]).append(a.get(k,np.zeros((len(v),)+next(x[2][k] for x in l if k in x[2]).shape[1:],np.float32)))
            r[m]=(np.concatenate(V),np.concatenate(Fc),{k:np.concatenate(x) for k,x in A.items()})
        return r
# ---------- head
EYE=np.array([.172,.292,.050]);ER=.104;ED=np.array([.64,.76,.05]) # big, dark, a little closer together and looking forward
GOLD=(.50,.190,.062);DEEP=(.33,.115,.038);CREAM=(.83,.735,.60);DARK=(.115,.056,.029)
def head(p,s=None):
    x=np.abs(p[...,0]);q=np.stack([x,p[...,1],p[...,2]],-1);f=ell(q,(0,-.02,.03),(.355,.36,.325));f=smin(f,ell(q,(.225,.10,-.135),(.180,.210,.165)),.10);f=smin(f,ell(q,(0,.300,-.060),(.132,.175,.105)),.085);f=smin(f,ell(q,(.056,.412,-.092),(.066,.060,.052)),.030);f=smin(f,ell(q,(0,.360,-.165),(.066,.070,.046)),.04)
    f=smin(f,cap(q,np.array([.066,.262,.222]),np.array([.232,.250,.128]),.026,.020),.045) # brow ridge, higher in the middle
    f=smax(f,-ell(q,EYE*[1.05,1.05,1.],(.102,.098,.098)),.028);return f
def ear(p,side,droop):
    """a thin cupped disc; droop folds it out and down"""
    return p
def hgeo():
    lo=(-.52,-.46,-.42);p,_=grid(lo,(.52,.50,.46),.010);return mc(head(p),lo,.010)
def furcol(p,rng):
    x=np.abs(p[:,0]);n=noise(p*9,2)*.03;gold=np.array(GOLD);deep=np.array(DEEP);cream=np.array(CREAM);dark=np.array(DARK);y,z=p[:,1],p[:,2]
    m=np.clip((z+.050+n*1.5+1.5*np.clip(-y+.06,0,.5))/.07+.5,0,1);muz=np.clip((y-.255+n)/.06,0,1)*np.clip((.080-x*.42-z+n)/.05,0,1);under=np.exp(-(((x-.215)/.085)**2+((z+.075)/.050)**2))*(y>.1)
    k=np.clip(np.maximum.reduce([1-m,muz,under]),0,1)[:,None];top=np.clip((z-.10)/.22,0,1)[:,None]*.75;c=gold*(1-top)+deep*top;c=c*(1-k)+cream*k
    def mark(w,a):
        nonlocal c;w=np.clip(w,0,1)[:,None]*a;c=c*(1-w)+dark*w
    mark(np.exp(-(x/(.026+.10*np.clip(.20-y,0,.7)))**2)*np.clip((z-.18+n)/.09,0,1)*np.clip((.17-y)/.10,0,1),.80);k2=(np.exp(-(x/.055)**2)*np.exp(-((z-.17)/.07)**2)*(y>.12)*.6)[:,None];c=c*(1-k2)+cream*k2       # stripe over the crown and down the back
    mark(np.exp(-((z+.060+.40*(y-.02)+n)/.046)**2)*np.clip((x-.25)/.05,0,1)*np.clip((.22-y)/.08,0,1),.85)                # cheek flash
    t_=np.clip((x-.060)/.165,0,1);mark(np.exp(-((z-(.248-.112*t_**1.1)+n*.3)/.021)**2)*np.clip((x-.045)/.02,0,1)*np.clip((.245-x)/.03,0,1)*(y>.08),.97)  # brows, tipped up in the middle
    de=L(np.stack([x,y,z],1)-EYE);mark(np.exp(-((de-ER)/.020)**2)*(z>-.02),.55);mark(np.exp(-((x-.235)**2+(y+.03)**2+(z-.27)**2)/.0085),.6)
    return c*np.exp(rng.normal(0,.13,(len(p),1)))
def furcol_v1(p,rng):
    """golden above, cream muzzle, cheeks and brow spots, a dark smudge running back from the cheek"""
    x=np.abs(p[:,0]);n=noise(p*9,2)*.03;gold=np.array([.74,.330,.085]);deep=np.array([.58,.215,.050]);cream=np.array([.84,.73,.57]);dark=np.array([.16,.085,.040])
    m=np.clip((p[:,2]+.055+n*1.5+1.5*np.clip(-p[:,1]+.06,0,.5))/.07+.5,0,1)       # 1 above the cheek line
    muz=np.clip((p[:,1]-.24+n)/.07,0,1)*np.clip((.085-x*.30-p[:,2]+n)/.05,0,1);brow=np.exp(-(((x-.135)/.05)**2+((p[:,2]-.185)/.032)**2))*(p[:,1]>.1)
    k=np.clip(np.maximum.reduce([1-m,muz,brow*.85]),0,1)[:,None];top=np.clip((p[:,2]-.12)/.22,0,1)[:,None]*.55;c=gold*(1-top)+deep*top;c=c*(1-k)+cream*k
    sm_=np.exp(-((p[:,2]+.055+.35*(p[:,1]-.0))/.040)**2)*np.clip((x-.26)/.05,0,1)*np.clip((.20-p[:,1])/.08,0,1);c=c*(1-.75*sm_[:,None])+dark*.75*sm_[:,None]
    return c*np.exp(rng.normal(0,.13,(len(p),1)))
def sample(v,f,n,rng):
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1);i=rng.choice(len(f),n,p=ar/ar.sum());r=rng.random((n,2));r=np.where(r.sum(1,keepdims=True)>1,1-r,r);return a[i]+(b[i]-a[i])*r[:,:1]+(c[i]-a[i])*r[:,1:]
def grow(p,nr,flow,ln,rng,seg=5,clump=.022,frizz=.10,grav=(0,0,-.12),pull=.55):
    """hair curves n x seg x 3, lying along the flow, tips gathered into clumps"""
    from scipy.spatial import cKDTree
    n=len(p);d=U(flow+nr*.62+rng.normal(0,frizz,(n,3)));t=np.linspace(0,1,seg)[None,:,None];bend=U(flow)*.55-nr*.25+np.asarray(grav)+rng.normal(0,frizz*.7,(n,3));c=p[:,None]+ln[:,None,None]*(d[:,None]*t+bend[:,None]*t*t*.55)
    if clump:
        k=max(4,int(n*.045));ci=rng.choice(n,k,replace=False);_,j=cKDTree(p[ci]).query(p);tip=c[ci[j]]-p[ci[j]][:,None]+p[ci[j]][:,None];w=(t**1.6)*pull*rng.uniform(.5,1,(n,1,1));c=c*(1-w)+tip*w
    return c
def headfur(s,n=95000,seed=1):
    rng=np.random.default_rng(seed);v,f=hgeo();p=sample(v,f,int(n*1.18),rng);p,nr=proj(lambda q,_:head(q),p,None,3);x=np.abs(p[:,0]);de=L(np.stack([x,p[:,1],p[:,2]],1)-EYE);dn=L(p-np.array([0,.468,-.045]));keep=(de>ER*1.02)&(dn>.040)&~((p[:,2]<-.24)&(p[:,1]<.05)&(rng.random(len(p))<.5))
    p,nr=p[keep][:n],nr[keep][:n];x=np.abs(p[:,0]);nose=np.array([0,.485,-.035]);fl=p-nose;fl=U(fl-(fl*nr).sum(1,keepdims=True)*nr);ey=np.stack([np.sign(p[:,0])*EYE[0],np.full(len(p),EYE[1]),np.full(len(p),EYE[2])],1);r=p-ey;de=L(r);fl=U(fl+U(r)*np.exp(-de/.05)[:,None]*1.3);fl[:,2]-=.25*np.clip((x-.2)/.1,0,1)
    d=L(p-nose);ln=np.interp(d,[0,.10,.22,.40,.62,.9],[.026,.036,.062,.105,.125,.135])*np.interp(de,[.08,.13],[.45,1]);ln*=rng.uniform(.62,1.15,len(p));ln=np.where(rng.random(len(p))<.05,ln*1.3,ln)
    t_=np.clip((x-.060)/.165,0,1);bw=np.exp(-((p[:,2]-(.248-.112*t_**1.1))/.024)**2)*np.clip((x-.045)/.02,0,1)*np.clip((.245-x)/.03,0,1)*(p[:,1]>.08);ln*=1+.35*bw;fl=U(fl+bw[:,None]*np.stack([-np.sign(p[:,0])*.9,0*x,1.1+0*x],1));c=grow(p,nr*(1+.5*bw)[:,None],fl,ln,rng);return c,furcol(p,rng),rng.uniform(.0021,.0032,len(p))
def STRAP(p):return .175+.115*np.clip(p[:,1]/.36,-1,1)
def earparts(side,droop,rng,n=5200,back=0.):
    """ear in head space: a cupped leaf, thin, darker outside, pink inside; droop 0 upright .. 1 folded down"""
    g=33;a,b=np.meshgrid(np.linspace(-1,1,g),np.linspace(0,1,g),indexing='ij');w=np.sqrt(np.clip(1-((b-.46)/.54)**2,0,1))*.156+.012*(1-b);X=a*w;Z=b*.285;cupd=.050*(1-a*a)*np.sin(np.pi*np.clip(b*1.05,0,1))-.018*b;roll=np.where(np.abs(a)>.8,(np.abs(a)-.8)*.05,0)
    q=np.stack([X,-cupd+roll,Z],-1).reshape(-1,3);t=q[:,2]/.285;an=(droop*(1-back)-.75*back)*(1.05*np.clip((t-.18)/.5,0,1)) # the tip folds forward as it droops
    y,z=q[:,1].copy(),q[:,2]-.285*.18*(t>.18);z0=.285*.18;m=t>.18;q[:,1]=np.where(m,y*np.cos(an)+z*np.sin(an),y);q[:,2]=np.where(m,z0+z*np.cos(an)-y*np.sin(an),q[:,2])
    R=Rz(np.radians(-side*30))@Ry(np.radians(side*(26+58*droop)))@Rx(np.radians(8+10*droop+34*back));o=np.array([side*.225,-.045,.262-.012*droop]);i,j=np.meshgrid(np.arange(g-1),np.arange(g-1),indexing='ij');k=i*g+j;f=np.stack([k,k+g,k+g+1,k+1],-1).reshape(-1,4);f=np.r_[f[:,[0,1,2]],f[:,[0,2,3]]];v=q@R.T+o
    e1,e2=v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]];fn=np.cross(e1,e2);vn=np.zeros_like(v)
    for c in range(3):np.add.at(vn,f[:,c],fn)
    vn=U(vn);out=-R@np.array([0,1.,0]);out=np.where((vn@out).mean()<0,-1,1) # which way is the back of the ear
    bn=vn*out;v2=v+bn*.006;V=np.r_[v,v2];F=np.r_[f if out<0 else f[:,::-1],(f[:,::-1] if out<0 else f)+len(v)];ii=np.r_[np.zeros(len(v)),np.ones(len(v))]
    r=sample(v,f,n,rng);from scipy.spatial import cKDTree;_,j=cKDTree(v).query(r);nb=bn[j];up=U(R@np.array([0,0,1.]));back=rng.random(n)<.80;nn=np.where(back[:,None],nb,-nb);fl=U(up-(nn@up)[:,None]*nn);ln=np.where(back,.034,.020)*rng.uniform(.6,1.2,n);h=grow(r+nn*np.where(back,.006,0)[:,None],nn*.6,fl,ln,rng,clump=0,frizz=.16);col=np.where(back[:,None],np.array([.20,.098,.045]),np.array([.66,.50,.42]))*np.exp(rng.normal(0,.15,(n,1)));return V,F,ii,h,col,np.full(n,.0019)
# ---------- the whole hamster
def build(pose,h=.0085,fur=95000,seed=1,hair=True):
    s=skel(pose);P=s['P'];B=Bag();rng=np.random.default_rng(seed);allp=np.array([s[k] for k in('pel','chest','neck','sl','sr','elL','elR','wL','wR','knL','knR','aL','aR')]);lo=allp.min(0)-.47;hi=allp.max(0)+.47
    cutpts=[(s['neck'],s['Rk']@np.array([0,.12,1.])),]
    def sf(p,s_):
        f=suit0(p,s_);n=U(s_['Rk']@np.array([0,.16,1.]));f=np.maximum(f,(p-s_['neck'])@n-.075) # open at the collar
        for a,b in(('elL','wL'),('elR','wR'),('knL','aL'),('knR','aR')):
            u=U(s_[b]-s_[a]);d=(p-s_[b])@u;q=L(p-s_[b]);f=np.where((q<.24),np.maximum(f,d+.005),f)
        return f
    v,f=field(s,sf,lo,hi,h,folds)
    # ---- panels: 0 orange, 1 white; boundaries carry a seam
    q=(v-s['chest'])@s['Rk'];qp=(v-s['pel'])@s['Rp'];dT=torso(v,s);dl={k:limb(v,s,k) for k in LIMB};isT=dT<np.minimum.reduce(list(dl.values()))+.01
    def lt(k):
        a,b,c,*_=LIMB[k];A,Bq,C=s[a],s[b],s[c];l1,l2=np.linalg.norm(Bq-A),np.linalg.norm(C-Bq);t1=(v-A)@U(Bq-A);t2=(v-Bq)@U(C-Bq);return np.where(cap(v,A,Bq,.1)<cap(v,Bq,C,.1),np.clip(t1,-.2,l1),l1+np.clip(t2,0,l2+.1))
    pan=np.full(len(v),-9.,np.float32) # signed: >0 white
    yoke=q[:,2]-.115-.10*np.abs(q[:,0])+.05*np.clip(q[:,1],-1,0);side=(np.abs(qp[:,0])-.300-.05*np.sin(np.clip(qp[:,2]*4,-1.5,1.5)));pan=np.where(isT,np.maximum(yoke,np.where(qp[:,2]<.36,side,-9)),pan)
    for k in LIMB:
        t=lt(k);m=(~isT)&(dl[k]<=np.minimum.reduce(list(dl.values()))+1e-6)
        if k[0]=='a':w=np.maximum(-(t-.085),.026-np.abs(t-.30))
        else:w=.040-np.abs(t-.335)
        pan=np.where(m,w,pan)
    zone=np.where(isT,0,np.where(np.minimum(dl['armL'],dl['armR'])<np.minimum(dl['legL'],dl['legR']),1,2));B.add('suit',v,f,pan=pan,zone=zone)
    S=lambda p:proj(full,p,s,7)
    # ---- collar, cuffs
    n=U(s['Rk']@np.array([0,.16,1.]));Fr=frame(n,s['Rk'][:,0]);t=np.linspace(0,2*np.pi,72,endpoint=False)
    t=np.linspace(0,2*np.pi,440,endpoint=False);rib=1+.13*np.cos(t*88)
    for k,(r,z,th) in enumerate(((.258,.040,.034),(.268,.080,.040),(.258,.120,.034))):B.add('knit',*tube(s['neck']+(Fr@np.array([np.cos(t)*r,np.sin(t)*r*.93,np.full(440,z)])).T,th*rib,12,True))
    for a,b,r in(('elL','wL',.103),('elR','wR',.103),('knL','aL',.138),('knR','aR',.138)):
        u=U(s[b]-s[a]);R=frame(u)
        for z in(-.022,.006):B.add('knit',*tube(s[b]+(R@np.array([np.cos(t)*r,np.sin(t)*r,np.full(440,z)])).T,.021*(1+.13*np.cos(t*44)),10,True))
    # ---- front zip: tape, teeth, chunky pull
    zz=np.linspace(.30,-.42,150);x=np.zeros_like(zz);g=np.stack([x,np.full_like(zz,.5),zz],1);k=np.clip((zz+.42)/.5,0,1)[:,None];wp=(s['pel']+ (g+[0,0,.10])@s['Rp'].T)*(1-k)+(s['chest']+(g*[1,1,.62]+[0,0,.05])@s['Rk'].T)*k;c,nr=S(wp);sg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];m=int(sg[-1]/.0125);ti=np.linspace(0,sg[-1],m);c2=np.stack([np.interp(ti,sg,c[:,i]) for i in range(3)],1);n2=U(np.stack([np.interp(ti,sg,nr[:,i]) for i in range(3)],1));B.add('web',*ribbon(c2,n2,.062,.006)[:2]);tg=U(np.gradient(c2,axis=0));sd=np.cross(tg,n2)
    for i in range(1,m-1):B.add('steel',*rb(np.stack([sd[i],tg[i],n2[i]],1),c2[i]+n2[i]*.008+sd[i]*(.006 if i%2 else -.006),(.0105,.0042,.0052),.0015))
    i=int(m*.10);R=np.stack([sd[i],tg[i],n2[i]],1);B.add('steel',*rb(R,c2[i]+n2[i]*.018,(.018,.024,.010),.006));B.add('strapo',*rb(R,c2[i]+n2[i]*.022+tg[i]*.055,(.013,.034,.006),.005))
    # ---- harness: shoulder straps to a back ring, belt, leg loops
    def strap(pts,w,name='web',th=.013,closed=False,lift=.004,m=70):
        pts=np.asarray(pts,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[pts,pts[:1]] if closed else pts,axis=0),axis=1))];from scipy.interpolate import CubicSpline;pp=np.r_[pts,pts[:1]] if closed else pts;cs=CubicSpline(d,pp,bc_type='periodic' if closed else 'natural');c=cs(np.linspace(0,d[-1],m+(1 if closed else 0)))[:m];c,nr=S(c)
        for _ in range(26):
            k_=(np.roll(c,1,0)+c+np.roll(c,-1,0))/3;k_=k_ if closed else np.r_[c[:1],k_[1:-1],c[-1:]];c=np.where(((k_-c)*nr).sum(1,keepdims=True)>0,k_,c)
            nr=U(np.roll(nr,1,0)+nr*2+np.roll(nr,-1,0)) if closed else np.r_[nr[:1],U(nr[:-2]+nr[1:-1]*2+nr[2:]),nr[-1:]]
        a=ribbon(c+nr*lift,nr,w,th,closed);B.add(name,a[0],a[1],uv=a[2]);return c,nr
    C=lambda x,y,z:s['chest']+s['Rk']@np.array([x,y,z]);Pp=lambda x,y,z:s['pel']+s['Rp']@np.array([x,y,z]);th=np.linspace(0,2*np.pi,14,endpoint=False)
    belt,bn=strap([Pp(.42*np.cos(a),.40*np.sin(a),.085-.02*np.sin(a)) for a in th],.085,'web',.016,True,m=110)
    for sd_ in(-1,1):
        strap([Pp(sd_*.15,.40,.10),C(sd_*.16,.33,-.10),C(sd_*.165,.27,.12),C(sd_*.155,.05,.31),C(sd_*.145,-.18,.20),C(sd_*.075,-.33,-.02),C(0,-.345,-.13)],.056)
        a,b=('pL','knL') if sd_<0 else('pR','knR');u=U(s[b]-s[a]);R=frame(u);strap([s[a]+u*.125+R@np.array([.22*np.cos(q_),.22*np.sin(q_),0]) for q_ in th],.052,'web',.012,True)
    strap([C(0,-.345,-.12),C(0,-.36,-.22),Pp(0,-.42,.09)],.056)
    c,nr=S(np.array([C(0,-.36,-.125)]));Rb=frame(nr[0],s['Rk'][:,0]);a=np.linspace(0,2*np.pi,40,endpoint=False);B.add('steel',*tube(c[0]+nr[0]*.028+(Rb@np.array([np.cos(a)*.040,np.sin(a)*.040,0*a])).T,.0085,10,True))
    # belt buckle, pouches, spanner, carabiner
    def onbelt(ang,dz=0.):
        c,nr=S(np.array([Pp(.44*np.sin(ang),.42*np.cos(ang),.085+dz)]));return c[0],nr[0],frame(nr[0],np.cross(s['Rp'][:,2],nr[0]))
    c,nr,R=onbelt(0);B.add('steel',*rb(R,c+nr*.026,(.052,.050,.011),.010));B.add('web',*rb(R,c+nr*.034,(.030,.028,.008),.006))
    for an,dz,b,mat in((1.35,-.045,(.062,.075,.036),'leather'),(-1.25,-.040,(.052,.062,.034),'leather'),(2.55,-.050,(.070,.066,.034),'leather')):
        c,nr,R=onbelt(an,dz);B.add(mat,*rb(R,c+nr*(b[2]+.012),b,.016));B.add(mat,*rb(R,c+nr*(b[2]*2+.012)+R[:,1]*b[1]*.42,(b[0]*1.05,b[1]*.62,.006),.005));B.add('steel',*cylm(R,c+nr*(b[2]*2+.02),.009,.004,16))
    c,nr,R=onbelt(-2.35,-.06);B.add('steel',*rb(R,c+nr*.030-R[:,1]*.050,(.0135,.095,.0065),.004));t2=np.linspace(-2.2,2.2,22);B.add('steel',*tube(c+nr*.030-R[:,1]*.170+(R@np.array([np.sin(t2)*.027,np.cos(t2+np.pi)*-.027*-1,0*t2])).T,.0095,8))
    c,nr,R=onbelt(1.95,-.07);a=np.linspace(0,2*np.pi,44,endpoint=False);B.add('anod',*tube(c+nr*.022+(R@np.array([np.cos(a)*.030,np.sin(a)*.058*(1+.12*np.cos(a)),0*a])).T,.0078,10,True))
    # ---- emblem: a cracked heart, held together with a bolt
    def emblem(c0,R,sc):
        tt=np.linspace(0,2*np.pi,241)[:-1];hx=16*np.sin(tt)**3/17;hy=(13*np.cos(tt)-5*np.cos(2*tt)-2*np.cos(3*tt)-np.cos(4*tt))/17+.12
        import shapely;from shapely.geometry import Polygon,LineString;ht=Polygon(np.c_[hx,hy]);cr=LineString([(.02,1.2),(-.02,.62),(.16,.40),(-.13,.14),(.10,-.12),(-.08,-.42),(.03,-.75),(0,-1.4)]).buffer(.062,cap_style=2,join_style=2);disc=Polygon(np.c_[1.42*np.cos(tt),1.42*np.sin(tt)])
        def slab(poly,z0,z1,mat):
            poly=poly.segmentize(.07)
            for g_ in shapely.get_parts(poly):
                pts=[];x0,y0,x1,y1=g_.bounds;gx,gy=np.meshgrid(np.arange(x0,x1,.09),np.arange(y0,y1,.09));inn=g_.buffer(-.05);k=shapely.contains_xy(inn,gx,gy) if not inn.is_empty else np.zeros(gx.shape,bool);ring=np.array(g_.exterior.coords)[:-1];allq=np.r_[ring,np.c_[gx[k],gy[k]]];from scipy.spatial import Delaunay;D=Delaunay(allq).simplices;cen=allq[D].mean(1);D=D[shapely.contains_xy(g_,cen[:,0],cen[:,1])];e1,e2=allq[D[:,1]]-allq[D[:,0]],allq[D[:,2]]-allq[D[:,0]];fl=(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])<0;D[fl]=D[fl][:,::-1]
                w3=c0+(R@np.c_[allq*sc,np.zeros(len(allq))].T).T;pp,_=S(w3);nr=R[:,2];dep=((pp-c0)@nr)[:,None];base=w3+nr*dep;from scipy.ndimage import uniform_filter1d;edge=np.r_[np.ones(len(ring)),np.zeros(len(allq)-len(ring))][:,None];top=base+nr*(z1-(z1-z0)*.35*edge);n0=len(ring);sidev=np.r_[base[:n0]+nr*(z0-.01),top[:n0]];i=np.arange(n0);j=(i+1)%n0;B.add(mat,top,D);B.add(mat,sidev,np.r_[np.c_[i,j,j+n0],np.c_[i,j+n0,i+n0]])
        slab(disc,0,.0125,'patch');rim=Polygon(np.c_[1.42*np.cos(tt),1.42*np.sin(tt)]).difference(Polygon(np.c_[1.27*np.cos(tt),1.27*np.sin(tt)]));a=np.linspace(0,2*np.pi,90,endpoint=False);w3=c0+(R@np.array([np.cos(a)*1.36*sc,np.sin(a)*1.36*sc,0*a])).T;pp,_=S(w3);B.add('strapo',*tube(w3+R[:,2]*(((pp-c0)@R[:,2])[:,None]+.012),.0085,8,True));slab(ht.buffer(-.02).difference(cr),.008,.027,'heart')
        bx_=c0+R@np.array([.0,.06*sc,.0]);pp,_=S(bx_[None]);bx_=bx_+R[:,2]*((pp[0]-c0)@R[:,2]);a=np.radians(-24);Rq=np.stack([R[:,0]*np.cos(a)+R[:,1]*np.sin(a),-R[:,0]*np.sin(a)+R[:,1]*np.cos(a),R[:,2]],1);ax=Rq[:,0];Rl=frame(ax,R[:,2]);B.add('steel',*cylm(Rl,bx_+R[:,2]*.030,.075*sc,.50*sc,20))
        for sgn,rr in((-1,.165),(1,.15)):t6=np.arange(6)/6*2*np.pi;B.add('steel',*lathe(Rl,bx_+R[:,2]*.030+ax*sgn*.50*sc,[(0,-.10*sc),(rr*sc*.9,-.10*sc),(rr*sc,-.07*sc),(rr*sc,.07*sc),(rr*sc*.9,.10*sc),(0,.10*sc)],6))
    c,nr=S(np.array([C(0,-.36,.055)]));up=s['Rk'][:,2];z=nr[0];x_=U(np.cross(up,z));emblem(c[0],np.stack([x_,np.cross(z,x_),z],1),.098)
    c,nr=S(np.array([C(-.165,.33,-.115)]));z=nr[0];x_=U(np.cross(up,z));emblem(c[0]+0*z,np.stack([x_,np.cross(z,x_),z],1),.040)
    # ---- boots
    for sd_,a,k in((-1,'aL','knL'),(1,'aR','knR')):
        u=U(s[k]-s[a]);tp=np.radians(P['tl'] if sd_<0 else P['tr']);fw=s['Rr']@np.array([sd_*.16,1.,0.]);fw=U(fw-(fw@u)*u);fw=U(fw*np.cos(tp)+u*np.sin(tp));R=np.stack([np.cross(fw,u),fw,u],1);R[:,2]=U(np.cross(R[:,0],R[:,1]));o=s[a]
        def bt(p,_):q=(p-o)@R;f=smin(cap(q,(0,0,.04),(0,0,-.09),.132,.128),ell(q,(0,.115,-.130),(.128,.185,.105)),.07);f=smin(f,ell(q,(0,-.02,-.125),(.125,.15,.105)),.05);return np.maximum(f,q[...,2]-.055)
        lo_=o-.40;p,_=grid(lo_,o+.40,.012);d=bt(p,s);q=(p-o)@R;up_=np.maximum(d-.006*np.clip(noise(p*14,2),-1,1),-(q[...,2]+.182));vv,ff=mc(up_,lo_,.012);ql=(vv-o)@R;B.add('boot',vv,ff,lz=ql[:,2],ly=ql[:,1])
        sole=smax(np.abs(q[...,2]+.200)-.026,smax(np.hypot(q[...,0]/.140,(q[...,1]-.045-0*q[...,0])/.235)-1,-9,.01)*.13,.014);tr=np.where((q[...,2]<-.208)&((q[...,1]*17)%1<.32),.02,-9);vv,ff=mc(np.maximum(sole,tr),lo_,.012);B.add('sole',vv,ff)
        cp=np.maximum(np.maximum(bt(p,s)-.010,-(q[...,1]-.185+.5*np.maximum(q[...,2]+.10,0))),-(q[...,2]+.182));vv,ff=mc(cp,lo_,.012);B.add('sole',vv,ff)
        for i in range(4):
            zc=.028-.038*i;yy=.128+(0 if i<2 else .055*(i-1.4));t=np.linspace(-1.15,1.15,16);pt=np.stack([np.sin(t)*.10,np.cos(t)*.055+yy-.045,np.full(16,zc-.004)],1);w,_g=proj(lambda p_,_s:bt(p_,None),o+pt@R.T,None,4);B.add('strapo',*tube(w+_g*.007,.0075,6))
        w=o+R@np.array([0,-.14,.03]);B.add('web',*tube(w+(R@np.array([0*t,-.035*np.cos(np.linspace(-1.5,1.5,16)),.05*np.sin(np.linspace(-1.5,1.5,16))])).T,.0085,6))
    # ---- paws: soft pink with four stubby fingers
    def paw(sd_,w,e,mirror):
        u=U(w-e);R=frame(u,s['Rr']@np.array([0,1.,0]));R=np.stack([R[:,0],R[:,1],R[:,2]],1);g=P['grip'];o=w+u*.035;f=[]
        def pf(p,_):
            q=(p-o)@R;d=ell(q,(0,0,.030),(.066,.058,.066))
            for i,a in enumerate((-.75,-.25,.25,.75)):b=np.array([.040,.058*a,.075]);c_=b+np.array([.024*(1-g)+.02*g,.026*a,.050*(1-g)+.018*g]);e_=c_+np.array([-.045*g,.004*a,.030*(1-g)-.012*g]);d=smin(d,smin(cap(q,b,c_,.0215,.019),cap(q,c_,e_,.019,.014),.008),.012)
            return smin(d,smin(cap(q,(.0,-.050,.035),(.034,-.066,.066),.019,.017),cap(q,(.034,-.066,.066),(.050-.02*g,-.050,.082),.017,.013),.008),.014)
        lo_=o-.17;p,_=grid(lo_,o+.19,.0075);vv,ff=mc(pf(p,None),lo_,.0075);B.add('paw',vv,ff);r=sample(vv,ff,5200,rng);r,nr=proj(pf,r,None,2);q=(r-o)@R;k=(q[:,2]<.075)&~((q[:,0]>.03)&(q[:,2]>.02));r,nr=r[k],nr[k];fl=U(u-(nr@u)[:,None]*nr);return grow(r,nr*.6,fl,.030*rng.uniform(.6,1.2,len(r)),rng,frizz=.12),np.array([.74,.62,.46])*np.exp(rng.normal(0,.12,(len(r),1))),np.full(len(r),.0020)
    H=[paw(-1,s['wL'],s['elL'],1),paw(1,s['wR'],s['elR'],0)] if True else []
    # ---- wrist winch on his right forearm
    u=U(s['wR']-s['elR']);out=s['Rr']@np.array(P.get('wup',(0.35,-.25,1.)),float);out=U(out-(out@u)*u);R=np.stack([np.cross(u,out),u,out],1);o=s['elR']+u*.125+out*.112
    B.add('shell',*rb(R,o+R@np.array([0,0,.012]),(.066,.098,.022),.014));B.add('steel',*cylm(np.stack([R[:,1],R[:,2],R[:,0]],1),o+R@np.array([0,-.012,.058]),.050,.044,36));B.add('anod',*cylm(np.stack([R[:,1],R[:,2],R[:,0]],1),o+R@np.array([.055,-.012,.058]),.058,.008,36));B.add('anod',*cylm(np.stack([R[:,1],R[:,2],R[:,0]],1),o+R@np.array([-.055,-.012,.058]),.058,.008,36))
    a=np.linspace(0,2*np.pi*9,9*26);B.add('cable',*tube(o+(R@np.array([np.linspace(-.040,.040,len(a)),-.012+np.cos(a)*.0535,.058+np.sin(a)*.0535])).T,.0048,6));B.add('shell',*cylm(np.stack([R[:,1],R[:,2],R[:,0]],1),o+R@np.array([.098,-.012,.058]),.036,.034,28));B.add('shell',*rb(R,o+R@np.array([0,.082,.045]),(.030,.018,.026),.008));B.add('steel',*cylm(R@np.array([[1,0,0],[0,0,1],[0,-1,0]]),o+R@np.array([0,.108,.050]),.017,.014,20));B.add('led',*cylm(R,o+R@np.array([.045,.070,.036]),.0075,.004,14))
    for y_ in(-.062,.050):t=np.linspace(0,2*np.pi,48,endpoint=False);w=s['elR']+u*(.125+y_)+(R@np.array([np.cos(t)*.121,0*t,np.sin(t)*.121-.0])).T;nr=U(w-(s['elR']+u*(.125+y_)));a_=ribbon(w,nr,.040,.010,True);B.add('web',a_[0],a_[1],uv=a_[2])
    s['exit']=o+R@np.array([0,.122,.050]);s['exdir']=u;s['Rw']=R
    if P['claw']:claw(B,s['exit']+u*.030,frame(u,out),1.)
    # ---- head parts in head space, then placed
    Rh,hc=s['Rh'],s['hc'];pl=lambda v:np.asarray(v)@Rh.T+hc;v,f=hgeo();B.add('skin',pl(v),f,col=furcol(v,rng)*.55)
    for sd_ in(-1,1):
        ce=EYE*[sd_,1,1]-np.array([sd_*.018,.032,0]);g=lathe(frame(U(ED*[sd_,1,1])),ce,[(ER*np.sin(a),-ER*np.cos(a)) for a in np.linspace(0,np.pi,26)],44);gz=U(U(ED*[sd_,1,1])+np.array([0,.04,-.16]));gv=np.asarray(g[0]);B.add('eye',pl(gv),g[1],ir=np.arccos(np.clip(U(gv-ce)@gz,-1,1)))
        zf=U(ED*[sd_,1,1]);Rf=frame(zf,np.array([0,0,1.]));a=np.linspace(0,2*np.pi,60,endpoint=False);lid=P['lid'];sad=P['sad'];rr=ER*.955;pt=np.array([np.cos(a)*rr*(1-lid*(np.cos(a)>0)*np.cos(a)**2)+0*a,np.sin(a)*rr,np.sqrt(np.maximum(ER**2-rr**2,0))+.004+0*a]);B.add('lidm',pl(ce+(Rf@pt).T),*[tube(ce+(Rf@pt).T,.0085,8,True)[1][:0]]) if False else B.add('lidm',*(lambda t_:(pl(t_[0]),t_[1]))(tube(ce+(Rf@pt).T,(.0046+.0012*np.sin(a)),8,True)))
        nl=U(np.array([sd_*.58,.16,.80]));al=np.radians(29+30*P['lid']);LR=lathe(frame(nl),ce,[(ER*1.045*np.sin(a),ER*1.045*np.cos(a)) for a in np.linspace(0,al,18)]+[(ER*1.0*np.sin(al),ER*1.0*np.cos(al))],52);lv=np.asarray(LR[0]);B.add('skin',pl(lv),LR[1],col=np.tile(np.array(DARK)*1.1,(len(lv),1)))
        rl=sample(lv,LR[1],2600,rng);rn=U(rl-ce);ok=rn@nl>np.cos(al)*1.0;rl,rn=rl[ok],rn[ok];ef_=np.clip(np.arccos(np.clip(rn@nl,-1,1))/al,0,1);fl_=U(rn*(rn@nl)[:,None]-nl+np.array([sd_*.25,.0,-.1]));kc=np.clip(ef_*1.2-.1,0,1)[:,None];lh=grow(rl,rn*.55,fl_,(.030-.010*ef_)*rng.uniform(.6,1.2,len(rl)),rng,clump=0,frizz=.14);H.append((lh@Rh.T+hc,(np.array(GOLD)*.8*(1-kc)+np.array(DARK)*1.2*kc)*np.exp(rng.normal(0,.15,(len(rl),1))),np.full(len(rl),.0021))) # short fur softens the edge of the lid
        ev,ef,ii,eh,ec,er=earparts(sd_,P['earl'] if sd_<0 else P['earr'],rng,back=float(np.clip(-P['wind'][1]/2.6,0,.58)));B.add('ear',pl(ev),ef,inn=ii);H.append((eh@Rh.T+hc,ec,er))
        for j in range(9): # whiskers
            o_=np.array([sd_*(.075+.013*(j%3)),.438-.018*(j%3),-.076-.018*(j//3)]);d=U(np.array([sd_*1.,.25-.28*(j%3)*.6,.22-.22*(j//3)])+rng.normal(0,.08,3));t=np.linspace(0,1,9)[:,None];ln=rng.uniform(.26,.40);c_=o_+d*t*ln+np.array([0,-.10,-.16])*t*t*ln+np.array(P['wind'])*t*t*ln*.6;B.add('whisk',pl(c_[0:1]*0+tube(c_,.0016*(1-t[:,0]*.75),5)[0]),tube(c_,.0016,5)[1])
    def nf(p,_):p=p-np.array([0,.036,-.016],np.float32);x=np.abs(p[...,0]);q=np.stack([x,p[...,1],p[...,2]],-1);f=smin(ell(q,(0,.424,-.026),(.044,.030,.029)),ell(q,(.021,.418,-.036),(.025,.025,.021)),.012);f=smax(f,-ell(q,(.021,.438,-.040),(.008,.012,.006)),.005);return smax(f,-(np.maximum(np.abs(p[...,0])-.0022,np.maximum(p[...,2]+.036,-(p[...,1]-.42)))),.004)
    lo_=np.array([-.07,.39,-.10]);p,_=grid(lo_,(.07,.50,.01),.0028);v,f=mc(nf(p,None),lo_,.0028);B.add('nose',pl(v),f)
    x=np.linspace(-.062,.062,23);w=np.stack([x,np.full(23,.50),-.132-.026*P['sad']*(x/.062)**2+.010*np.exp(-(x/.012)**2)],1);w,g=proj(lambda p_,_s:head(p_),w,None,5);B.add('lidm',pl(tube(w+g*.001,.0050,6)[0]),tube(w,.005,6)[1])
    # goggles, off duty: hanging round his neck on their own strap
    strap([C(.205,.33,.095),C(.262,.16,.215),C(.215,-.08,.300),C(.10,-.235,.300),C(0,-.27,.290),C(-.10,-.235,.300),C(-.215,-.08,.300),C(-.262,.16,.215),C(-.205,.33,.095)],.050,'gstrap',.012,False,.020)
    for sd_ in(-1,1):
        w,g=S(np.array([C(sd_*.104,.42,.060)]));z=U(g[0]*.8+s['Rk']@np.array([sd_*.10,.55,.10]));R=frame(z,s['Rk']@np.array([1.,0,0]));o=w[0]+g[0]*.050;k=.86;Lz=lambda pr:[(a*k,b*k) for a,b in pr]
        B.add('rubber',*lathe(R,o,Lz([(.080,-.045),(.112,-.040),(.118,-.010),(.110,.010),(.090,.012)]),44));B.add('brass',*lathe(R,o,Lz([(.090,.004),(.108,.006),(.112,.020),(.106,.038),(.092,.042),(.086,.034),(.086,.020)]),44));B.add('lens',*lathe(R,o,Lz([(.088*np.sin(q_),.004+.033*np.cos(q_*1.0)) for q_ in np.linspace(1.5,.0,12)]),44));B.add('gin',*lathe(R,o,Lz([(.09,-.012),(0,-.012)]),44))
        for q_ in range(5):an=q_*2*np.pi/5;B.add('steel',*cylm(R,o+R@np.array([np.cos(an)*.1*k,np.sin(an)*.1*k,.040*k]),.0046,.003,10))
    w,g=S(np.array([C(0,.42,.070)]));B.add('brass',*rb(frame(g[0],s['Rk']@np.array([1.,0,0])),w[0]+g[0]*.062,(.026,.011,.011),.005))
    # tail: a small pink stub that found the gap in the suit
    c,nr=S(np.array([Pp(0,-.42,-.20)]));t=np.linspace(0,1,8)[:,None];B.add('paw',*tube(c[0]+nr[0]*t*.15+s['Rp'][:,2]*(.085*t**2),np.linspace(.034,.013,8),12))
    out=B.out()
    if hair:
        c,col,r=headfur(s,fur,seed);w=np.array(P['wind'],float)
        if np.any(w):t=np.linspace(0,1,c.shape[1])[None,:,None];c=c+w[None,None]*t**1.7*np.linalg.norm(c[:,-1]-c[:,0],axis=1)[:,None,None]*.6
        H.append((c@Rh.T+hc,col,r));H=(np.concatenate([a[0] for a in H]).astype(np.float32),np.concatenate([a[1] for a in H]).astype(np.float32),np.concatenate([a[2] for a in H]).astype(np.float32))
    return out,(H if hair else None),s
def claw(B,o,R,k):
    """magnetic claw: a puck with three folding fingers"""
    B.add('steel',*cylm(R,o,.030*k,.022*k,30));B.add('anod',*cylm(R,o+R[:,2]*.026*k,.036*k,.007*k,30));B.add('rubber',*cylm(R,o+R[:,2]*.036*k,.027*k,.004*k,30))
    for i in range(3):
        a=i*2*np.pi/3;d=R@np.array([np.cos(a),np.sin(a),0]);p=[o+d*.030*k,o+d*.062*k+R[:,2]*.022*k,o+d*.056*k+R[:,2]*.060*k,o+d*.030*k+R[:,2]*.074*k];t=np.linspace(0,1,14);q=np.array([[np.interp(x,[0,.33,.7,1],[w[j] for w in p]) for j in range(3)] for x in t]);B.add('steel',*tube(q,np.linspace(.0095,.0050,14)*k,8))
SIT=dict(pel=(-6,0,0),spine=(-14,0,0),chest=(-12,0,0),head=(2,16,5),hl=(-.40,.22,.20),hr=(.43,.18,.20),fl=(-.21,.60,-.06),fr=(.22,.58,-.12),el=(-1,-.7,.2),er=(1,-.8,.2),kl=(-.1,.3,1),kr=(.1,.3,1),tl=-18,tr=-28,earl=.92,earr=.12,claw=1,grip=.35,wup=(.5,-.3,1.))
if __name__=='__main__':
    import time;t=time.time();P,H,s=build(SIT);print({k:(len(v[0]),len(v[1])) for k,v in P.items()},H[0].shape,round(time.time()-t,1))
    np.savez('/root/w/scene/ck_test.npz',**{f'{k}|{a}':x for k,v in P.items() for a,x in {'v':v[0],'f':v[1],**{'@'+q:w for q,w in v[2].items()}}.items()},H=H[0],HC=H[1],HR=H[2],exit=s['exit'],exdir=s['exdir'])
