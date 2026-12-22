"""paper.webp and wood.webp, the two page textures: generated paper fibre, and a CC0 walnut veneer flattened and darkened"""
import numpy as np,cv2,os
R=np.random.default_rng(4); D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/img/home/')
def pn(n,s):   # periodic noise
    a=R.normal(0,1,(n,n)); f=np.fft.fft2(a); k=np.hypot(np.fft.fftfreq(n)[:,None]*n,np.fft.fftfreq(n)[None]*n); b=np.real(np.fft.ifft2(f*np.exp(-(k*s/n)**2*20))); return b/b.std()
n=640; c=np.array([239,227,203.])[None,None]*(1+.004*pn(n,60)+.008*pn(n,14)+.010*pn(n,2))[...,None]
f=np.zeros((n,n),'f4')
for i in range(420):   # fibres
    x,y,a,l=R.random()*n,R.random()*n,R.random()*6.3,R.uniform(6,26); b=R.uniform(-.8,.8); p=[(x+np.cos(a+b*t)*l*t,y+np.sin(a+b*t)*l*t) for t in np.linspace(0,1,7)]
    for ox in (-n,0,n):
        for oy in (-n,0,n): cv2.polylines(f,[np.int32((np.array(p)+(ox,oy))*8)],False,float(R.choice([-1,1])*R.uniform(.3,1)),1,cv2.LINE_AA,3)
c=c+f[...,None]*np.array([7,8,9.]); cv2.imwrite(D+'paper.webp',np.clip(c,0,255).astype('u1')[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,72])
import glob; t=[x for x in glob.glob(os.environ['HOME_TEX']+'/black_walnut_veneer_02_d*')]; print(t); w=cv2.imread(t[0]).astype('f4')/255; w=cv2.resize(w,(1000,1000),interpolation=cv2.INTER_AREA); L=w.mean(-1,keepdims=True); L=(L-cv2.GaussianBlur(np.pad(L[...,0],250,mode="wrap"),(0,0),60)[250:-250,250:-250,None]); L=L/L.std()
c=np.array([30,20,13.])[None,None]*(1+.20*np.clip(L,-2.5,2.5)); cv2.imwrite(D+'wood.webp',np.clip(c,0,255).astype('u1')[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,60])
