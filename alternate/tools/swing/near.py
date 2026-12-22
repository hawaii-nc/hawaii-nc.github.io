# facades beside the flight path as real geometry: recessed panes, piers, sills, cornices, parapets, storefronts, roof plant
import sys;sys.path.insert(0,'/root/w/lib')
import numpy as np,shapely,time
from shapely.geometry import Polygon,box
from styles import ST
t0=time.time();d=dict(np.load('/root/w/scene/bld.npz'));V,N,S,K,B=d['V'].astype(np.float64),d['N'],d['S'],d['K'],d['B'];rng=np.random.default_rng(3)
AX=79.;Y0,Y1=360,1008
OV={1081406:('pier',(.05,.05,.055)),1023163:('curtain',(.44,.47,.50)),1083719:('bronze',(.05,.043,.036)),1023158:('pier',(.56,.53,.47)),1023161:('bronze',(.045,.045,.05)),1034522:('grid',(.50,.47,.41)),1034815:('bronze',(.10,.08,.06)),1034510:('pier',(.52,.48,.41))}
nm=[s['n'] for s in ST]
for b,(n,c) in OV.items():
    i=np.where(d['bin']==b)[0];d['sty'][i]=nm.index(n);d['tint'][i]=c
np.savez('/root/w/scene/bld.npz',**d);sty,tint,top,cx=d['sty'],d['tint'],d['top'],d['cx']
Q=[];M=[];UV=[];TI=[];RN=[] # quads, material, uv, tint, random
WALL,FRAME,GLASS,SPAN,SHOP,SIGN,ROOF,METAL=range(8)
def add(q,m,uv,ti,rn=None):
    n=len(q)
    if not n:return
    Q.append(q.astype(np.float32));M.append(np.broadcast_to(m,(n,)).astype(np.int8));UV.append(np.broadcast_to(uv,(n,4,2)).astype(np.float32));TI.append(np.broadcast_to(ti,(n,3)).astype(np.float32));RN.append(rng.random(n).astype(np.float32) if rn is None else rn.astype(np.float32))
def quad(u0,u1,v0,v1,w):return [(u0,v0,w),(u1,v0,w),(u1,v1,w),(u0,v1,w)]
def boxq(u0,u1,v0,v1,w0,w1): # front + 4 sides, facing out
    return [quad(u0,u1,v0,v1,w1),[(u0,v0,w0),(u0,v0,w1),(u0,v1,w1),(u0,v1,w0)],[(u1,v0,w1),(u1,v0,w0),(u1,v1,w0),(u1,v1,w1)],[(u0,v1,w1),(u1,v1,w1),(u1,v1,w0),(u0,v1,w0)],[(u0,v0,w0),(u1,v0,w0),(u1,v0,w1),(u0,v0,w1)]]
def module(s,bw,fh):
    a=(1-s['ww'])/2;b=1-a;lo=s['sill'];hi=lo+s['wh'];r=s['rec'];W=[];A=lambda q,m:W.extend([(x,m) for x in q]);fx,fy=.05/bw,.05/fh
    if s['sp']<1:
        p=s['pier']
        A([quad(0,a,0,1,p),quad(b,1,0,1,p),[(a,0,p),(a,0,-r),(a,1,-r),(a,1,p)],[(b,0,-r),(b,0,p),(b,1,p),(b,1,-r)]],WALL)
        A([quad(a,b,0,lo,-r+.05),quad(a,b,hi,1,-r+.05)],SPAN);A(boxq(a,b,lo-fy,lo+fy,-r,-r+.09)+boxq(a,b,hi-fy,hi+fy,-r,-r+.09),FRAME);A([quad(a,b,lo,hi,-r)],GLASS)
    else:
        A([quad(0,1,0,lo,0),quad(0,1,hi,1,0),quad(0,a,lo,hi,0),quad(b,1,lo,hi,0)],WALL)
        A([[(a,lo,0),(a,lo,-r),(a,hi,-r),(a,hi,0)],[(b,lo,-r),(b,lo,0),(b,hi,0),(b,hi,-r)],[(a,lo,0),(b,lo,0),(b,lo,-r),(a,lo,-r)],[(a,hi,-r),(b,hi,-r),(b,hi,0),(a,hi,0)]],WALL)
        if s['n']!='ribbon':A(boxq(a-.03,b+.03,lo-.035,lo,0,.09),WALL)
        A([quad(a,b,lo,hi,-r)],GLASS)
        for q in(boxq(a,a+fx,lo,hi,-r,-r+.06),boxq(b-fx,b,lo,hi,-r,-r+.06),boxq(a,b,lo,lo+fy,-r,-r+.06),boxq(a,b,hi-fy,hi,-r,-r+.06)):A(q,FRAME)
        if s['mull'][1]:m=(lo+hi)/2;A(boxq(a,b,m-fy*.6,m+fy*.6,-r,-r+.05),FRAME)
    return np.array([q for q,_ in W]),np.array([m for _,m in W])
sel=(abs(cx[B][:,0]-AX)<135)&(cx[B][:,1]>Y0)&(cx[B][:,1]<Y1)&(K==0);drop=np.zeros(len(N),bool);cnt=0
for i in np.where(sel)[0]:
    p=V[S[i]:S[i]+N[i]];e=np.roll(p,-1,0)-p;L=np.hypot(e[:,0],e[:,1]);j=L.argmax()
    if L[j]<.3:continue
    nr=np.zeros(3);q=np.roll(p,-1,0);nr[0]=((p[:,1]-q[:,1])*(p[:,2]+q[:,2])).sum();nr[1]=((p[:,2]-q[:,2])*(p[:,0]+q[:,0])).sum();l=np.hypot(*nr[:2])
    if l<1e-3:continue
    n=np.array([nr[0]/l,nr[1]/l]);dd=np.array([-n[1],n[0]]) # u runs left to right seen from outside
    if n[1]>.75:continue                                      # north faces are behind the camera
    u=p[:,:2]@dd;w0=(p[:,:2]@n).mean();u0=u.min();Wd=u.max()-u0;z=p[:,2]
    c=p[:,:2].mean(0)
    if abs(c[0]-AX)>95 and not(z.max()>60):continue
    P=Polygon(np.c_[u-u0,z])
    if not P.is_valid:P=P.buffer(0)
    if P.area<2:continue
    b=B[i];s=ST[sty[b]];ti=tint[b];o=lambda a:np.stack([a[...,0]*dd[0]+u0*dd[0]+(w0+a[...,2])*n[0],a[...,0]*dd[1]+u0*dd[1]+(w0+a[...,2])*n[1],a[...,1]],-1)
    base=5.4 if z.min()<1 and top[b]>12 else z.min() if z.min()>.5 else 0.;street=z.min()<1 and top[b]>12
    nbay=int(round(Wd/s['bay']));boxes=[]
    if nbay>=1 and Wd>s['bay']*.7:
        bw=Wd/nbay;fh=s['floor'];nf=int((z.max()-base-.3)/fh)
        if nf>0:
            uu,ff=np.meshgrid(np.arange(nbay),np.arange(nf));uu=uu.ravel();ff=ff.ravel();cb=shapely.box(uu*bw+1e-3,base+ff*fh+1e-3,(uu+1)*bw-1e-3,base+(ff+1)*fh-1e-3);ins=shapely.contains(P,cb);uu,ff=uu[ins],ff[ins]
            if len(uu):
                mq,mm=module(s,bw,fh);A=np.empty((len(uu),len(mq),4,3));A[...,0]=(uu[:,None,None]+mq[None,:,:,0])*bw;A[...,1]=base+(ff[:,None,None]+mq[None,:,:,1])*fh;A[...,2]=mq[None,:,:,2]
                rn=np.repeat(rng.random(len(uu))[:,None],len(mq),1);uv=A[...,:2].copy();gi=mm==GLASS;uv[:,gi]=np.array([[0,0],[1,0],[1,1],[0,1]])
                A[:,int(np.where(gi)[0][0]),:,2]+=rng.normal(0,.010,(len(uu),1))*np.array([-1,1,1,-1])+rng.normal(0,.010,(len(uu),1))*np.array([-1,-1,1,1]) # panes are never quite parallel
                add(o(A).reshape(-1,4,3),np.tile(mm,len(uu)),uv.reshape(-1,4,2),ti,rn.ravel());boxes=list(shapely.box(uu*bw,base+ff*fh,(uu+1)*bw,base+(ff+1)*fh));cnt+=len(uu)
    if street: # shopfronts
        nb=max(1,int(round(Wd/6.)));bw=Wd/nb
        for k in range(nb):
            r=(k*bw,0,(k+1)*bw,5.4)
            if not P.contains(box(r[0]+.01,.01,r[2]-.01,5.39)):continue
            boxes.append(box(*r));a,b2=r[0]+.45,r[2]-.45;v=rng.random();sg=np.array([(.75,.72,.66),(.05,.05,.06),(.42,.08,.06),(.07,.2,.14),(.8,.42,.08),(.09,.13,.25),(.6,.58,.52)][rng.integers(7)])
            def one(q,m,t=ti):
                q=np.array(q,float).reshape(-1,4,3);add(o(q),m,q[...,:2],t,np.full(len(q),v))
            one([quad(r[0],a,0,5.4,0),quad(b2,r[2],0,5.4,0),quad(a,b2,4.7,5.4,0)],WALL);one([[(a,0,0),(a,0,-.5),(a,4.7,-.5),(a,4.7,0)],[(b2,0,-.5),(b2,0,0),(b2,4.7,0),(b2,4.7,-.5)],[(a,4.7,-.5),(b2,4.7,-.5),(b2,4.7,0),(a,4.7,0)]],WALL)
            g=np.array(quad(a,b2,.5,3.7,-.5));add(o(g[None]),SHOP,np.array([[[0,0],[1,0],[1,1],[0,1]]]),sg,np.array([v]))
            one(boxq(a,b2,0,.5,-.5,-.4),FRAME);one(boxq(a,b2,3.7,4.6,-.5,.12),SIGN,sg)
            for m in np.linspace(a,b2,4):one(boxq(m-.05,m+.05,.5,3.7,-.5,-.38),FRAME)
            if rng.random()<.22:one([[(a,3.0,1.5),(b2,3.0,1.5),(b2,3.9,.05),(a,3.9,.05)],[(a,2.75,1.5),(b2,2.75,1.5),(b2,3.0,1.5),(a,3.0,1.5)]],SIGN,sg*.9) # awning
    rest=P.difference(shapely.union_all(boxes)) if boxes else P
    if rest.area>.05:
        tr=shapely.get_parts(shapely.constrained_delaunay_triangles(rest));t=np.array([np.array(q.exterior.coords)[:3] for q in tr if q.area>1e-4])
        if len(t):
            a=np.concatenate([t,t[:,2:]],1)
            cr=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,2,0]-a[:,0,0])*(a[:,1,1]-a[:,0,1]);a[cr<0]=a[cr<0][:,[0,2,1,1]];a=np.dstack([a,np.zeros(a.shape[:2])]);add(o(a),WALL,a[...,:2],ti)
    if s['n'] in('prewar','brick') and z.max()>top[b]*.55 and Wd>3: # cornice and string courses in stepped stone
        zt=z.max()
        for k,(h0,h1,pr) in enumerate([(-1.5,-1.1,.22),(-1.1,-.55,.5),(-.55,0,.85)]):
            q=np.array(boxq(-pr*.6,Wd+pr*.6,zt+h0,zt+h1,0,pr),float);add(o(q),WALL,q[...,:2],ti*1.06)
        den=np.arange(.3,Wd-.3,.62)
        if len(den):
            q=np.array(boxq(0,.3,zt-1.1,zt-.72,.0,.42),float);a=np.repeat(q[None],len(den),0);a[...,0]+=den[:,None,None];add(o(a.reshape(-1,4,3)),WALL,a.reshape(-1,4,3)[...,:2],ti)
        if street and zt>20:
            q=np.array(boxq(-.05,Wd+.05,5.4+3*s['floor']-.35,5.4+3*s['floor']+.05,0,.28),float);add(o(q),WALL,q[...,:2],ti*1.05)
    drop[i]=True
print('windows',cnt,'walls',drop.sum(),round(time.time()-t0,1))
# roofs near the path: parapets, plant, tanks
tank=[];rsel=(abs(cx[B][:,0]-AX)<420)&(cx[B][:,1]>Y0-100)&(cx[B][:,1]<Y1)&(K==1)
for i in np.where(rsel)[0]:
    p=V[S[i]:S[i]+N[i]];z=p[:,2]
    if np.ptp(z)>.4 or z.mean()<8:continue
    P=Polygon(p[:,:2])
    if not P.is_valid:P=P.buffer(0)
    if P.area<30:continue
    b=B[i];z=z.mean();inn=P.buffer(-.38)
    if inn.is_empty:continue
    for g in shapely.get_parts(P):
        r=np.array(shapely.geometry.polygon.orient(g).exterior.coords);e0,e1=r[:-1],r[1:];h=1.1
        dv=e1-e0;l=np.hypot(*dv.T);m=l>.2;e0,e1,dv,l=e0[m],e1[m],dv[m],l[m];nn=np.c_[dv[:,1],-dv[:,0]]/l[:,None];i0,i1=e0-nn*.35,e1-nn*.35
        f=lambda a,zz:np.c_[a,np.full(len(a),zz)]
        for q in(np.stack([f(e0,z),f(e1,z),f(e1,z+h),f(e0,z+h)],1),np.stack([f(i1,z),f(i0,z),f(i0,z+h),f(i1,z+h)],1),np.stack([f(e0,z+h),f(e1,z+h),f(i1,z+h),f(i0,z+h)],1)):add(q,WALL,q[...,:2]*.5,tint[b]*(.95))
    x0,y0,x1,y1=inn.bounds
    for _ in range(int(min(14,P.area/60))):
        cxy=rng.uniform((x0,y0),(x1,y1));w=rng.uniform(.8,3.4,2);hh=rng.choice([.9,1.4,2.2,3.0]);bx=box(cxy[0]-w[0],cxy[1]-w[1],cxy[0]+w[0],cxy[1]+w[1])
        if not inn.contains(bx):continue
        q=np.array(boxq(cxy[0]-w[0],cxy[0]+w[0],cxy[1]-w[1],cxy[1]+w[1],z+.25,z+.25+hh),float);g=rng.uniform(.25,.6);add(q,METAL,q[...,:2],np.array([g,g,g*1.02]))
    if d['year'][b]<1962 and z>18 and z>top[b]*.7 and P.area>90 and rng.random()<.55:
        for _ in range(20):
            c=rng.uniform((x0,y0),(x1,y1))
            if inn.contains(box(c[0]-2.6,c[1]-2.6,c[0]+2.6,c[1]+2.6)):tank.append((c[0],c[1],z,rng.uniform(.85,1.2),rng.random()*6.3));break
Q=np.concatenate(Q);print('quads',len(Q),'tanks',len(tank),round(time.time()-t0,1))
np.savez('/root/w/scene/near.npz',q=Q,m=np.concatenate(M),uv=np.concatenate(UV),ti=np.concatenate(TI),rn=np.concatenate(RN),drop=drop,tank=np.array(tank))
