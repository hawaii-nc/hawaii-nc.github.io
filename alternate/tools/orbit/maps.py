"""Colour maps for far.cpp, from the simulated winds.  python3 maps.py <texdir> <giant uv.npy> <moon uv.npy> <giant width> <moon width>"""
import sys,subprocess,os,numpy as np
from scipy.ndimage import gaussian_filter as gf,gaussian_filter1d as g1,map_coordinates as mc
D,G,Mo,PW,MW=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);AD=os.path.join(D,"..","advect");f4=np.float32
only=sys.argv[6] if len(sys.argv)>6 else "prm"
def adv(uv,w,T,vs=1.):
    dt=float(np.load(uv.replace(".npy","_dt.npy"))[0]);o=os.path.join(D,"adv.f32");subprocess.run([AD,uv,str(dt),str(w),str(w//2),",".join(map(str,T)),o,str(vs)],check=True)
    a=np.fromfile(o,f4).reshape(len(T),w//2,w,2);os.remove(o);return a
def n1(r,n,s):a=r.standard_normal(n);a=g1(a,s,mode="wrap");return (a/a.std()).astype(f4)
def wrapnoise(r,h,w,s):
    a=gf(r.standard_normal((h,w)).astype(f4),s,mode=("nearest","wrap"));return a/a.std()
def fbm(r,h,w,s0,n,gain=.55,ay=1.):
    o=np.zeros((h,w),f4);k=1.
    for i in range(n):
        s=s0/2**i;d=max(1,int(min(s,s*ay)/3));a=wrapnoise(r,h//d,w//d,(s*ay/d,s/d));o+=k*(a if d==1 else mc(a,np.meshgrid(np.arange(h)/d-.5+.5/d,np.arange(w)/d-.5+.5/d,indexing="ij"),order=1,mode="grid-wrap").astype(f4));k*=gain
    return o/o.std()
def samp(a,x,y): # x in sheet widths, y 0..1
    h,w=a.shape;return mc(a,[y*h-.5,(x%1)*w-.5],order=1,mode="grid-wrap").astype(f4)
if "p" in only:
    r=np.random.default_rng(4);w,h=PW,PW//2;A=adv(G,w,[.05,.16,.42],.40);X=((np.arange(w)+.5)/w)[None,:].astype(f4)
    lat=np.linspace(-90,90,4096).astype(f4)
    # pale belts and zones: latitude, colour. Creams, sand, dusty rose; cooler and greyer to the poles
    K=np.array([[-90,.50,.51,.51],[-74,.57,.57,.55],[-66,.66,.65,.61],[-60,.58,.56,.52],[-54,.72,.69,.63],[-47,.61,.55,.48],[-42,.76,.72,.64],[-36,.66,.57,.47],[-30,.80,.75,.66],[-25,.70,.60,.49],[-20,.60,.48,.38],[-15,.74,.66,.56],[-9,.84,.79,.70],[-3,.78,.71,.61],[2,.85,.80,.71],[8,.82,.76,.66],[13,.66,.54,.43],[18,.58,.45,.35],[22,.76,.68,.57],[28,.83,.78,.69],[34,.69,.61,.51],[39,.77,.73,.66],[45,.64,.59,.52],[51,.73,.71,.66],[58,.60,.59,.56],[66,.66,.66,.64],[74,.55,.56,.55],[90,.48,.50,.51]],f4)
    base=np.stack([g1(np.interp(lat,K[:,0],K[:,i]),22) for i in (1,2,3)],1).astype(f4)
    th=(.040*n1(r,4096,26)+.034*n1(r,4096,9)+.022*n1(r,4096,3.2)).astype(f4)
    out=None;f1=fbm(r,1024,2048,30,5,.6,.35);f2=fbm(r,1024,2048,9,4,.7,.6)
    Yl,Ys,Yx=A[2,...,1],A[1,...,1],A[0,...,1]
    lum=np.interp(Yl*4095,np.arange(4096),th)*.55+np.interp(Ys*4095,np.arange(4096),th)*.75
    lum+=.030*samp(f1,X+A[2,...,0],Yl)+.034*samp(f1,(X+A[1,...,0])*2,Ys*2%1)+.026*samp(f2,(X+A[1,...,0])*2,Ys*2%1)+.016*samp(f2,(X+A[0,...,0])*4,Yx*4%1)
    hue=samp(f1,X+A[2,...,0]+.37,Yl)
    out=np.stack([np.interp((.62*Yl+.38*Ys)*4095,np.arange(4096),base[:,i]) for i in range(3)],-1).astype(f4)
    out*=np.exp(lum[...,None]*np.array([.86,1.0,1.22],f4)*1.25)
    out*=1+hue[...,None]*np.array([.012,0,-.022],f4)
    ycol=((np.arange(h)+.5)/h-.5)*180;p=np.clip((abs(ycol)-66)/16,0,1)[:,None,None]**1.5;out=out*(1-p*.10)
    out=np.clip(out*.86,0,1);np.round(out*65535).astype(np.uint16).tofile(D+"/planet.u16")
    from PIL import Image;Image.fromarray(np.uint8(np.clip(out[::-1],0,1)**(1/2.2)*255)).resize((2048,1024),3).save(D+"/planet.png");Image.fromarray(np.uint8(np.clip(out[int(h*.52):int(h*.52)+1080,1000:2920][::-1],0,1)**(1/2.2)*255)).save(D+"/planet_crop.png")
if "m" in only:
    r=np.random.default_rng(11);w,h=MW,MW//2;A=adv(Mo,w,[.06,.2,.62]);X=((np.arange(w)+.5)/w)[None,:].astype(f4)
    a=fbm(r,1024,2048,60,6,.62);b=fbm(r,1024,2048,14,5,.68);la=np.abs(((np.arange(h)+.5)/h-.5)*180)[:,None]
    band=.25*np.cos(np.radians(la*5.2))-.05                                  # wetter tropics and storm tracks, drier belts between
    s=.95*samp(a,X+A[2,...,0],A[2,...,1])+.55*samp(b,(X+A[1,...,0])*2,A[1,...,1]*2%1)+.34*samp(b,(X+A[0,...,0])*5,A[0,...,1]*5%1)
    fine=fbm(r,h//2,w//2,5,3,.7);s+=.20*np.repeat(np.repeat(fine,2,0),2,1)
    s=s/s.std()*1.15+band*1.5-.62;ht=np.clip(1/(1+np.exp(-1.9*s)),0,1);cov=np.clip((ht-.40)/.36,0,1)**1.25
    np.round(np.stack([ht,cov],-1)*65535).astype(np.uint16).tofile(D+"/cloud.u16")
    from PIL import Image;Image.fromarray(np.uint8(cov[::-1]*255)).resize((2048,1024),3).save(D+"/cloud.png")
if "r" in only:
    r=np.random.default_rng(3);n=1<<17;RI,RO=1.2,2.72;R=RI+(RO-RI)*(np.arange(n)+.5)/n;px=n/(RO-RI)
    def N(s,seedmul=1):return n1(r,n,max(.8,s*px))
    ed=lambda a,w:1/(1+np.exp(-np.clip((R-a)/w,-60,60)));box=lambda a,b,w=.0006:ed(a,w)*(1-ed(b,w))
    j=(.55*N(.02)+.75*N(.006)+.8*N(.0022)+.7*N(.0008)+.6*N(.00028)+.4*N(.0001));st=np.sign(N(.0035))*.5+.5;st=g1(st.astype(f4),2.)
    tau=box(1.235,1.52,.002)*(.030+.09*np.clip((R-1.235)/.285,0,1)**1.5)*np.exp(.75*j)*(1+1.8*(N(.004)>1.35))
    tau+=box(1.52,1.955,.0008)*np.clip(1.25+.75*np.sin((R-1.52)*7.2)+.85*j*.8+.9*(st-.5),.18,3.6)
    tau+=box(1.955,2.07,.0008)*.010*np.exp(.6*j)+box(1.985,1.989,.0002)*.55+box(2.021,2.024,.00015)*.30+box(2.040,2.047,.0006)*.07
    wav=np.zeros(n)
    for a,k,s in[(2.095,2600,.018),(2.142,3400,.013),(2.187,3000,.016),(2.236,4200,.011),(2.268,5200,.009)]:
        d=np.clip(R-a,0,None);wav+=np.where(d>0,np.sin(k*d*(1+60*d))*np.exp(-d/s)*1.15,0)
    tau+=box(2.07,2.332,.0007)*np.clip(.62+.16*j+.30*wav+.10*np.sin((R-2.07)*24),.06,2.2)*(1-box(2.247,2.2505,.0002)*.985)*(1-box(2.3065,2.3078,.0001)*.97)
    tau+=box(2.348,2.392,.0009)*.34*np.exp(.30*j)
    tau+=box(2.392,2.60,.006)*.115*np.exp(1.0*j)*(1+3.*np.exp(-((R-2.455)/.0025)**2)+4*np.exp(-((R-2.533)/.0012)**2)+3*np.exp(-((R-2.418)/.0010)**2))
    tau+=.22*np.exp(-((R-2.655)/.0009)**2)+.10*np.exp(-((R-2.6585)/.0005)**2)+.03*np.exp(-((R-2.650)/.003)**2)
    tint=np.clip(.62+.22*np.tanh(j*.5)-.38*box(1.235,1.52,.01)-.45*box(1.955,2.07,.002)+.12*box(2.07,2.33,.003),0,1);dust=np.clip(.10+.42*box(2.392,2.68,.012)+.55*box(1.955,2.07,.002)+.40*box(1.235,1.52,.01),0,1)
    np.stack([tau,tint,dust],1).astype(f4).tofile(D+"/ring.f32")
