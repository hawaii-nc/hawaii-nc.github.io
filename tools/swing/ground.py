import sys;sys.path.insert(0,'/root/w/lib')
from geo import *;import cv2,time
from tiles import fbm
PART=sys.argv[1];cv2.setNumThreads(2);t0=time.time();rng=np.random.default_rng(5);RD=polys('roadbed');PK=polys('park');HY=polys('hydro');MD=polys('median')
if 0:print({str(p.get('sub_code') or p.get('feat_code')):0 for _,p in PK}.keys(),list(PK[0][1].items())[:8])
def ras(ps,x0,y1,s,w,h,v=255,im=None):
    im=np.zeros((h,w),np.uint8) if im is None else im;sh=4
    for r,_ in ps:
        a=r[0]
        if a[:,0].max()<x0 or a[:,0].min()>x0+w/s or a[:,1].min()>y1 or a[:,1].max()<y1-h/s:continue
        cv2.fillPoly(im,[(np.stack([(q[:,0]-x0)*s,(y1-q[:,1])*s],1)*16).round().astype(np.int32) for q in r],v,cv2.LINE_AA,sh)
    return im
def lin(c):
    for i in range(0,len(c),512):
        q=np.clip(c[i:i+512],0,1);c[i:i+512]=np.where(q<=.0031308,q*12.92,1.055*q**(1/2.4)-.055)
    return c.astype(np.float32)
def noise(rng,h,w,cell,o=4):
    out=np.zeros((h,w),np.float32)
    for k in range(o):
        c=max(1.5,cell/2**k);a=rng.normal(0,1,(int(h/c)+4,int(w/c)+4)).astype(np.float32);out+=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)*.6**k
    return (out/out.std()).astype(np.float32)
if PART=='w':
    x0,x1,y0,y1,s=-2300,2700,-700,6300,.8;w,h=int((x1-x0)*s),int((y1-y0)*s);rd=ras(RD,x0,y1,s,w,h)/np.float32(255);pk=ras(PK,x0,y1,s,w,h)/np.float32(255);wt=ras(HY,x0,y1,s,w,h)/255.
    n=noise(rng,h,w,40);c=np.ones((h,w,3),np.float32)*np.float32([.27,.262,.248]);c*=(1+.06*n)[...,None]
    g=np.float32([.075,.105,.032])*(1+.22*noise(rng,h,w,70))[...,None];c=c*(1-pk[...,None])+g*pk[...,None]
    c=c*(1-rd[...,None])+np.float32([.085,.087,.09])*(1+.07*n)[...,None]*rd[...,None];c=c*(1-wt[...,None])+np.float32([.012,.028,.034])*wt[...,None]
    cv2.imwrite('/root/w/tex/gw.png',(lin(c)[...,::-1]*255).astype(np.uint8));cv2.imwrite('/root/w/tex/gw_w.png',(wt*255).astype(np.uint8));np.savez_compressed('/root/w/scene/masks.npz',pk=(pk*255).astype(np.uint8),rd=(rd*255).astype(np.uint8),wt=(wt*255).astype(np.uint8),ext=np.array([x0,x1,y0,y1,s]))
else:
    x0,x1,y0,y1,s=-20,190,340,1064,12.;w,h=int((x1-x0)*s),int((y1-y0)*s);rd=ras(RD,x0,y1,s,w,h)
    ym=lambda y:int(round((y1-y)*s));xm=lambda x:int(round((x-x0)*s))
    col=rd[:,xm(66)]>127;d=np.diff(col.astype(int));a=np.where(d==1)[0];b=np.where(d==-1)[0];st=sorted([(y1-q/s,y1-p/s) for p,q in zip(a,b)]);mid=[ym((st[i][1]+st[i+1][0])/2) for i in range(len(st)-1)];ed=[]
    for m in mid:
        r=np.where(rd[m,xm(60):xm(115)]>127)[0];ed.append((60+r[0]/s,60+r[-1]/s))
    L,Rr=np.median(ed,0);print('streets',np.round(st,1).tolist(),'avenue',L.round(2),Rr.round(2))
    R1=rd/np.float32(255);n=noise(rng,h,w,160,5);fine=noise(rng,h,w,3,2);c=np.ones((h,w,3),np.float32)*np.array([.30,.292,.275],np.float32)*(1+.05*n+.035*fine)[...,None]
    j=np.zeros((h,w),np.float32);p=int(1.52*s);j[::p]=1;j[1::p]=1;j[:,::p]=1;j[:,1::p]=1;tone=np.kron(rng.normal(1,.05,(h//p+1,w//p+1)).astype(np.float32),np.ones((p,p),np.float32))[:h,:w];c*=tone[...,None]*(1-.35*j[...,None])
    gum=(rng.random((h//3+1,w//3+1))<.004).astype(np.uint8);gum=cv2.resize(gum,(w,h),interpolation=cv2.INTER_NEAREST);c*=(1-.3*gum)[...,None]
    as_=np.ones((h,w,3),np.float32)*np.array([.072,.073,.075],np.float32)*(1+.10*n+.10*fine)[...,None]
    nl=5;lw=(Rr-L)/nl;xx=(np.arange(w)/s+x0-L)/lw;whl=np.exp(-((xx%1-.27)/.10)**2)+np.exp(-((xx%1-.73)/.10)**2);oil=np.exp(-((xx%1-.5)/.10)**2);as_*=(1+.16*whl-.16*oil).astype(np.float32)[None,:,None]
    for _ in range(120): # utility cuts and patches
        px,py=rng.uniform(L,Rr-1),rng.uniform(y0,y1);a,b2=rng.uniform(.8,2.6),rng.uniform(1,14);as_[ym(py+b2):ym(py),xm(px):xm(px+a)]*=rng.uniform(.68,1.28)
    mk=np.zeros((h,w),np.float32);inside=lambda yy:any(a-6.5<yy<b2+6.5 for a,b2 in st)
    for k in range(1,nl):
        x=L+k*lw;y=y0
        while y<y1:
            if not inside(y) and not inside(y+3):mk[ym(y+3):ym(y),xm(x-.06):xm(x+.06)]=1
            y+=12.2
    for a,b2 in st:
        for yc in((a-5.2,a-1.7),(b2+1.7,b2+5.2)):
            for x in np.arange(L+.3,Rr-.4,1.05):mk[ym(yc[1]):ym(yc[0]),xm(x):xm(x+.5)]=1
        for xc in((L-5.4,L-1.9),(Rr+1.9,Rr+5.4)):
            for y in np.arange(a+.3,b2-.4,1.05):mk[ym(y+.5):ym(y),xm(xc[0]):xm(xc[1])]=1
        mk[ym(a-6.6):ym(a-7.0),xm(L):xm(Rr)]=1
    mk*=np.clip(.86+.22*n+.35*fine*.4,.25,1);as_=as_*(1-mk[...,None])+np.float32([.62,.62,.60])*mk[...,None]
    mh=np.zeros((h,w),np.uint8)
    for _ in range(110):cv2.circle(mh,(xm(rng.uniform(L+.6,Rr-.6)),ym(rng.uniform(y0,y1))),int(.36*s),1,-1)
    as_*=(1-.55*mh)[...,None]
    c=c*(1-R1[...,None])+as_*R1[...,None];curb=cv2.dilate(rd,np.ones((5,5)))-rd;c=c*(1-curb[...,None]/np.float32(255))+np.float32([.36,.355,.34])*(curb[...,None]/np.float32(255))
    pk=ras(PK,x0,y1,s,w,h)/np.float32(255);pk[:ym(1003)-1]=np.maximum(pk[:ym(1003)-1],0);c=c*(1-pk[...,None])+np.float32([.075,.105,.032])*(1+.2*n+.15*fine)[...,None]*pk[...,None]
    c=lin(c);cv2.imwrite('/root/w/tex/ga.png',(c[...,::-1]*255).astype(np.uint8));json.dump(dict(streets=st,L=float(L),R=float(Rr)),open('/root/w/scene/ave.json','w'))
    cv2.imwrite('/root/w/out/ga.png',cv2.resize((c[ym(640):ym(560),:,::-1]*255).astype(np.uint8),None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA));print(round(time.time()-t0,1))
