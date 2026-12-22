# grade for the quiet moments: stillcomp.py phone-d|phone-p|sit|hang dir scale out
import sys;sys.path.insert(0,'/root/w/lib');import comp;from comp import *;from stillcam import *
def disk(a,r):
    k=int(np.ceil(r))*2+1;y,x=np.mgrid[:k,:k]-(k//2);m=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32);return cv2.filter2D(a,-1,m/m.sum(),borderType=cv2.BORDER_REFLECT)
def main(what,dr,sc,out):
    if what.startswith('phone'):
        fmt=what[-1];q=still(fmt);W,H=[int(v*sc) for v in q['size']];q=dict(q,c=SPOT+q['c'],sh=0.);comp.pose=lambda f,m:q;comp.shafts=lambda f,m,di,w,h:np.zeros((h,w),np.float32);import shutil,os
        os.makedirs(f'{dr}/pl{fmt}',exist_ok=True);shutil.copy(f'{dr}/city-{fmt}.exr',f'{dr}/pl{fmt}/000.exr');c=city(0,fmt,f'{dr}/pl{fmt}',W,H);c=disk(c.astype(np.float32),2.6*sc);exp=1.15
        if os.path.exists(f'{dr}/{what}.exr'):R=rd(f'{dr}/{what}.exr');h=np.nan_to_num(up(np.stack([pick(R,k) for k in 'RGBA'],-1),W,H));A=np.clip(h[...,3:],0,1);c=c*(1-A)+np.maximum(h[...,:3],0)
        cv2.imwrite(out,(grade(c,0,W,H,exp=exp,grain=.005)[...,::-1]*255+.5).astype(np.uint8));return
    R=rd(f'{dr}/{what}.exr');h=np.nan_to_num(np.stack([pick(R,k) for k in 'RGBA'],-1));A=np.clip(h[...,3:],0,1);A0=A;lum=h[...,:3].max(-1,keepdims=True);m=((lum<1e-4)&(A<.97)).astype(np.float32);bl=lambda x:cv2.GaussianBlur(x[...,0],(0,0),9)[...,None];sh=bl(A*m)/np.maximum(bl(m),1e-3);A=np.where(m>0,np.clip((sh-.06)/.94,0,1)*.8,A);u=np.maximum(h[...,:3],0)/np.maximum(A,1e-3);o=agx(u*1.05);cv2.imwrite(out,(np.concatenate([o[...,::-1],A],-1)*255+.5).astype(np.uint8))
if __name__=='__main__':main(sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4])
