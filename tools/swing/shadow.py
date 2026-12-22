# height above which the sun reaches, per ground cell (the city is a height field): used for shafts and for the sun on Cheeks
import sys;sys.path.insert(0,'/root/w/lib');import numpy as np,cv2
d=np.load('/root/w/scene/bld.npz');V,N,S,K,B=[d[k] for k in 'V N S K B'.split()]
x0,x1,y0,y1,s=-330,560,330,1430,2.;w,h=int((x1-x0)*s),int((y1-y0)*s);H=np.zeros((h,w),np.float32);z=np.add.reduceat(V[:,2],S)/N;c=np.stack([np.add.reduceat(V[:,i],S)/N for i in(0,1)],1);I=np.where((K==1)&(c[:,0]>x0-60)&(c[:,0]<x1+60)&(c[:,1]>y0-60)&(c[:,1]<y1+60))[0];I=I[np.argsort(z[I])]
for i in I:cv2.fillPoly(H,[((V[S[i]:S[i]+N[i],:2]-[x0,y0])*s*16).round().astype(np.int32)],float(z[i]),shift=4)
def sm(az,el):
    a,e=np.radians(az),np.radians(el);D=np.array([np.sin(a),np.cos(a)]);O=H.copy()
    for t in np.arange(1,560)*.75:
        M=np.float32([[1,0,-D[0]*t*s],[0,1,-D[1]*t*s]]);O=np.maximum(O,cv2.warpAffine(H,M,(w,h),flags=cv2.INTER_NEAREST)-t*np.tan(e))
    return O
if __name__=='__main__':
    cv2.setNumThreads(4);P=[]
    for az,el in((108,41),(116,44),(124,46),(134,48)):
        O=sm(az,el);np.save(f'/root/w/scene/sh_{az}_{el}.npy',O);q=O[int((480-y0)*s):int((1030-y0)*s),int((55-x0)*s):int((120-x0)*s)];lit=(q<.5)&(H[int((480-y0)*s):int((1030-y0)*s),int((55-x0)*s):int((120-x0)*s)]<1);rd=lit[:,int(22*s):int(41*s)];print(az,el,'road lit by 50 m:',[round(float(rd[int(i*s):int((i+50)*s)].mean()),2) for i in range(0,550,50)]);P.append(np.flipud(np.where(lit,255,np.clip(q,0,180)*.8)).astype(np.uint8))
    cv2.imwrite('/root/w/out/sh.png',np.hstack(P));np.savez('/root/w/scene/hf.npz',H=H,ext=np.array([x0,x1,y0,y1,s]))
