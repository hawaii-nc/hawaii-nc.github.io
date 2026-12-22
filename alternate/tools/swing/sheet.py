import sys,cv2,numpy as np,glob,os
d,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);fs=sorted(glob.glob(d))
if len(sys.argv)>5:fs=fs[::int(sys.argv[5])]
r=[]
for f in fs:i=cv2.imread(f);i=cv2.resize(i,(w,int(w*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA);cv2.putText(i,os.path.basename(f)[:3],(6,20),0,.55,(255,255,255),2);r.append(i)
while len(r)%cols:r.append(np.zeros_like(r[0]))
cv2.imwrite(out,np.vstack([np.hstack(r[i:i+cols]) for i in range(0,len(r),cols)]))
