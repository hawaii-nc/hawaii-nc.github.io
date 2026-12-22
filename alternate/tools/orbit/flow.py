"""Weather for the giant and its ocean moon: a real 2D fluid simulation, not noise.
Barotropic vorticity equation on a 360 x 180 degree periodic sheet (pseudo-spectral, AB3). Jets are held up by relaxation and stirred
by small storms, so the bands curl, shear and shed vortices on their own. Velocity snapshots go to <out>.npy for advect.cpp.
  python3 flow.py giant|moon <out.npy> [nx]"""
import sys,time,numpy as np,scipy.fft as F
kind,out=sys.argv[1],sys.argv[2];NX=int(sys.argv[3]) if len(sys.argv)>3 else 1536
NY=NX//2;L=2.0;f4=np.float32;W=dict(workers=4 if len(sys.argv)<5 else int(sys.argv[4]))
rng=np.random.default_rng(7 if kind=="giant" else 21)
kx=(2*np.pi/L*np.arange(NX//2+1)).astype(f4)[None,:];ky=(2*np.pi*np.fft.fftfreq(NY,1/NY)).astype(f4)[:,None]
k2=kx*kx+ky*ky;ik2=np.where(k2>0,1/np.maximum(k2,1e-9),0).astype(f4);kmax=np.pi*NY
deal=((np.abs(kx)<kmax*.667)&(np.abs(ky)<kmax*.667)).astype(f4)
y=(np.arange(NY)+.5)/NY;lat=(y-.5)*180
fft=lambda a:F.rfft2(a.astype(f4),**W);ifft=lambda a:F.irfft2(a,s=(NY,NX),**W).astype(f4)
if kind=="giant":
    # alternating jets, a broad fast one on the equator, narrower and weaker toward the poles
    U=1.0*np.exp(-(lat/9.5)**2);c=[(-17,-.55,4),(-25,.5,3.6),(-32.5,-.45,3.4),(-40,.42,3.2),(-47,-.34,3),(-54,.3,3),(-61,-.22,3),(-68,.2,3),
       (16.5,-.5,3.8),(24,.62,3.4),(31,-.42,3.2),(38,.36,3.2),(45,-.32,3),(52,.28,3),(59,-.22,3),(66,.18,3)]
    for a,b,w in c:U=U+b*np.exp(-((lat-a)/w)**2)
    U=U-U.mean();T,dt,beta,relax,stir,snap=2.2,.13/NY,60.0,14.,70.,72
else:
    U=.3*np.sin(np.radians(lat)*6)*np.cos(np.radians(lat));U=U-U.mean();T,dt,beta,relax,stir,snap=1.7,.15/NY,7.0,.5,40.,48
drag=1.2 if kind=="giant" else .2
Uh=np.fft.fft(U);qbar=-np.real(np.fft.ifft(1j*2*np.pi*np.fft.fftfreq(NY,1/NY)*Uh)).astype(f4)[:,None]
def ringnoise(k0,dk):
    a=fft(rng.standard_normal((NY,NX)));k=np.sqrt(k2);a*=np.exp(-((k-k0)/dk)**2);b=ifft(a);return b/b.std()
q=np.repeat(qbar,NX,1)+(4 if kind=="giant" else 20)*(ringnoise(2*np.pi*9,2*np.pi*5)+.6*ringnoise(2*np.pi*26,2*np.pi*9))
if kind=="giant":
    # a few long-lived ovals sitting in the anticyclonic lanes
    X=(np.arange(NX)+.5)/NX*L
    for lo,la,r,s in [(.42,-21,.026,-95),(1.31,-36,.014,-90),(1.02,-43.5,.011,80),(.8,27.5,.012,85),(1.7,34.5,.016,95),(.2,42,.010,-80),(1.55,-28,.010,85),(.62,-50,.010,-80)]:
        dx=np.minimum(abs(X-lo),L-abs(X-lo))[None,:];dy=(y-(la/180+.5))[:,None];q+=s*np.exp(-(dx**2/(2.2*r*r)+dy**2/(r*r)))
qh=fft(q)*deal;qbh=fft(np.repeat(qbar,NX,1));n=int(T/dt);save=set(np.linspace(n*.45,n-1,snap).astype(int));S=[];R=[];t0=time.time();hyp=np.exp(-dt*3000*(np.sqrt(k2)/kmax)**8*1.0).astype(f4)
storm=fft(ringnoise(2*np.pi*38,2*np.pi*10))
for i in range(n):
    if i%14==0:storm=fft(ringnoise(2*np.pi*38,2*np.pi*10)*(np.cos(np.radians(lat))[:,None]))
    ph=-qh*ik2;u=ifft(-1j*ky*ph);v=ifft(1j*kx*ph)
    if i in save:S.append(np.stack([u,v]).astype(np.float32)[:, ::1, ::1])
    N=-fft(u*ifft(1j*kx*qh)+v*ifft(1j*ky*qh))-beta*2*np.pi*fft(v)-relax*(qh-qbh)*(kx==0)-drag*qh*(kx>0)+stir*storm
    N*=deal;R=[N]+R[:2]
    d=N if len(R)<3 else (23*R[0]-16*R[1]+5*R[2])/12
    qh=(qh+dt*d)*hyp
    if i==40:print("eta",(time.time()-t0)/40*n,"s for",n,"steps",flush=True)
    if i%400==0:
        um=float(np.abs(u).max());print(i,um,float(ifft(qh).std()),flush=True)
        if not um<9:sys.exit("unstable: lower dt")
S=np.array(S);np.save(out,S);np.save(out.replace(".npy","_dt.npy"),np.array([dt*n*.55/(snap-1)]))
import PIL.Image as I
z=ifft(qh);I.fromarray(np.uint8(np.clip(z/z.std()*40+128,0,255))).save(out.replace(".npy","_q.png"));print(S.shape,time.time()-t0)
