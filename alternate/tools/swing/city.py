# builds city meshes (npz) in the local street frame with flattened terrain
import sys;sys.path.insert(0,'/root/w/lib')
from geo import *;from styles import *;import cv2,time
from scipy import ndimage
t0=time.time();rng=np.random.default_rng(7)
yr={int(r['bin']):(int(r.get('construction_year') or 0),float(r.get('height_roof') or 0)*F) for r in json.load(open('/root/w/geo/foot.json'))}
V=[];N=[];K=[];B=[];BI=[];nb=0
for a in('12','13'):
    d=np.load(f'/root/w/gml/DA{a}.npz');xy=rot(d['v'][:,:2].astype(np.float64));V.append(np.c_[xy,d['v'][:,2]]);N.append(d['n']);K.append(d['k']);B.append(d['b']+nb);BI.append(d['bin']);nb+=len(d['bin'])
V,N,K,B,BI=map(np.concatenate,(V,N,K,B,BI));S=np.r_[0,np.cumsum(N)[:-1]]
pb=np.repeat(B,N)
# terrain from building ground surfaces
gz=np.full(nb,np.inf);g=np.repeat(K==2,N);np.minimum.at(gz,pb[g],V[g,2]);cx=np.zeros((nb,2));c=np.bincount(pb,minlength=nb);cx[:,0]=np.bincount(pb,V[:,0],nb)/np.maximum(c,1);cx[:,1]=np.bincount(pb,V[:,1],nb)/np.maximum(c,1)
ok=np.isfinite(gz)&(c>0);G=20.;lo=V[:,:2].min(0)-200;sh=(((V[:,:2].max(0)+200-lo)/G).astype(int)+1)[::-1];num=np.zeros(sh);den=np.zeros(sh);ij=((cx[ok]-lo)/G).astype(int)
np.add.at(num,(ij[:,1],ij[:,0]),gz[ok]);np.add.at(den,(ij[:,1],ij[:,0]),1)
a=ndimage.gaussian_filter(num,4);b=ndimage.gaussian_filter(den,4);a2=ndimage.gaussian_filter(num,25);b2=ndimage.gaussian_filter(den,25);ter=(a+a2*.02)/(b+b2*.02+1e-9)
gz=np.where(ok,gz,0.);V[:,2]-=gz[pb]            # every building stands on z=0
top=np.zeros(nb);np.maximum.at(top,pb,V[:,2])
sty=np.zeros(nb,np.int8);tint=np.zeros((nb,3),np.float32);year=np.zeros(nb,int)
for i in range(nb):
    y,_=yr.get(int(BI[i]),(0,0));year[i]=y;s=pick(y,top[i],rng);sty[i]=s;p=PAL[ST[s]['n']];tint[i]=np.array(p[rng.integers(len(p))])*rng.uniform(.86,1.12)*(1+rng.normal(0,.025,3))
np.savez('/root/w/scene/bld.npz',V=V.astype(np.float32),N=N,S=S,K=K,B=B,top=top,sty=sty,tint=tint,year=year,cx=cx,bin=BI)
print('buildings',nb,'polys',len(N),'t',round(time.time()-t0,1))
m=(abs(cx[:,0]-79)<110)&(cx[:,1]>380)&(cx[:,1]<1010)&(top>25)
for i in np.where(m)[0][np.argsort(cx[m][:,1])]:print(BI[i],cx[i].round(),round(top[i]),year[i],ST[sty[i]]['n'],end=' | ')
