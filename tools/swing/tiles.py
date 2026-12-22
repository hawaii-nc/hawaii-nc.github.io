# baked facade tiles for far walls: <n>_m.png (R glass, G wall luminance, B interior), <n>_n.png normal
import sys;sys.path.insert(0,'/root/w/lib')
import numpy as np,cv2
from styles import ST
from concurrent.futures import ProcessPoolExecutor
C=16;PX=128;NN=C*PX
def fbm(rng,n,o=5):
    out=np.zeros((n,n),np.float32)
    for k in range(o):
        m=4*2**k;a=rng.normal(0,1,(m,m)).astype(np.float32);a=np.pad(a,((2,2),(2,2)),mode='wrap');b=cv2.resize(a,(int(n*(m+4)/m),)*2,interpolation=cv2.INTER_CUBIC);p=(b.shape[0]-n)//2;out+=b[p:p+n,p:p+n]*.55**k
    return out/out.std()
def make(i):
    s=ST[i];rng=np.random.default_rng(100+i);H=np.zeros((NN,NN),np.float32);G=np.zeros_like(H);L=np.full_like(H,.5);I=np.zeros_like(H);TX=np.zeros_like(H);TY=np.zeros_like(H)
    mx,my=s['bay']/PX,s['floor']/PX
    a0=int((1-s['ww'])/2*PX);a1=PX-a0;b0=int(s['sill']*PX);b1=int((s['sill']+s['wh'])*PX)
    row=rng.normal(0,.05,C);colr=rng.normal(0,.03,C)
    for r in range(C):
        band=rng.random()<.10 # a whole floor with blinds
        for c in range(C):
            y=r*PX;x=c*PX;L[y:y+PX,x:x+PX]*=1+row[r]+colr[c]+rng.normal(0,.03)
            strip=s['sp']<1
            if strip:
                H[y:y+PX,x+a0:x+a1]=-s['rec'];L[y:y+PX,x+a0:x+a1]*=s['sp'];H[y:y+PX,x:x+a0]=s['pier'];H[y:y+PX,x+a1:x+PX]=s['pier']
            H[y+b0:y+b1,x+a0:x+a1]=-s['rec'];G[y+b0:y+b1,x+a0:x+a1]=1
            TX[y+b0:y+b1,x+a0:x+a1]=rng.normal(0,.011);TY[y+b0:y+b1,x+a0:x+a1]=rng.normal(0,.009)
            q=rng.random();dark=rng.uniform(.01,.05);I[y+b0:y+b1,x+a0:x+a1]=dark
            drop=0 if q<.42 and not band else rng.choice([.25,.4,.55,.8,1.]) # row 0 is the bottom of the tile
            if drop:
                t=int(b1-(b1-b0)*drop);I[y+t:y+b1,x+a0:x+a1]=rng.uniform(.22,.5)
            fr=max(2,int(.05/mx))
            for w in(slice(x+a0,x+a0+fr),slice(x+a1-fr,x+a1)):G[y+b0:y+b1,w]=0;L[y+b0:y+b1,w]*=.6;H[y+b0:y+b1,w]+=.05
            for w in(slice(y+b0,y+b0+fr),slice(y+b1-fr,y+b1)):G[w,x+a0:x+a1]=0;L[w,x+a0:x+a1]*=.6;H[w,x+a0:x+a1]+=.05
            if s['mull'][1]:
                m=(b0+b1)//2;G[y+m-2:y+m+2,x+a0:x+a1]=0;L[y+m-2:y+m+2,x+a0:x+a1]*=.6
            if not strip and s['n']!='ribbon':L[y+b0-6:y+b0,x+a0-5:x+a1+5]*=1.12;H[y+b0-6:y+b0,x+a0-5:x+a1+5]=.10
    f=fbm(rng,NN,6);wall=1-G
    if s['wall']=='brick':
        yy=np.arange(NN)*my/.075;H-=(.006*((yy%1)<.16))[:,None]*wall;L*=1+.06*rng.normal(0,1,(NN,1)).astype(np.float32)*wall
    if s['wall']=='stone':
        for r in range(0,NN,PX//2):H[r:r+1]-=.01*wall[r:r+1];L[r:r+1]*=.86
    streak=cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(32,NN)).astype(np.float32),(0,0),3,sigmaY=.1),(NN,NN),interpolation=cv2.INTER_CUBIC);streak/=streak.std()+1e-6
    L*=1+.045*f*wall+.035*streak*wall
    ao=np.clip(1+(H-cv2.GaussianBlur(np.pad(H,64,mode='wrap'),(0,0),9)[64:-64,64:-64])*.9/max(.15,s['rec']),.45,1.08);L*=ao;I*=np.clip(ao+.1,.4,1)
    Hs=cv2.GaussianBlur(np.pad(H,8,mode='wrap'),(0,0),.9)[8:-8,8:-8]
    dx=(np.roll(Hs,-1,1)-np.roll(Hs,1,1))/(2*mx);dy=(np.roll(Hs,-1,0)-np.roll(Hs,1,0))/(2*my)
    nx=np.clip(-dx,-1.2,1.2)*(1-G)+TX*G;ny=np.clip(-dy,-1.2,1.2)*(1-G)+TY*G;nz=np.ones_like(nx);l=np.sqrt(nx*nx+ny*ny+1);n=np.stack([nx/l,ny/l,nz/l],-1)
    m=np.stack([G,np.clip(L,0,1),np.clip(I,0,1)],-1)[::-1];n=n[::-1]*.5+.5
    cv2.imwrite(f'/root/w/tex/{s["n"]}_m.png',(m[...,::-1]*255+.5).astype(np.uint8));cv2.imwrite(f'/root/w/tex/{s["n"]}_n.png',(n[...,::-1]*65535+.5).astype(np.uint16));return s['n']
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:print(list(e.map(make,range(len(ST)))))
