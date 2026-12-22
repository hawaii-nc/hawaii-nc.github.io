"""Runs the whole pipeline.  python3 film.py <d|p> <count> <scale> <far spp> <near spp> <outdir> [i i i ...]
Every step skips what is already on disk, so it can be stopped and started. Set ORBIT_WORK (textures, binaries, cache) and BLENDER."""
import sys,os,json,subprocess,time,numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import path,comp
W=os.environ["ORBIT_WORK"];HERE=os.path.dirname(os.path.abspath(__file__));TX=os.environ.get("ORBIT_TEX",W+"/tex")
def pm():
    s=lambda f:os.path.getsize(TX+"/"+f);return dict(pw=int((s("planet.u16")/3)**.5+.5),mw=int((s("cloud.u16")/2)**.5+.5))
def states(fmt,n,scale,tag):
    o=[]
    for k,(i,j,m) in enumerate(path.times(n)):
        st=path.state((i+j/m)/(n-1),fmt=="p");b=f"{W}/{tag}/{i:03d}"+(f"_{j}" if j else "");st.update(i=k,base=not j,scale=scale,suna=path.SUNA,sunb=path.SUNB,cola=path.COLA,colb=path.COLB,out=b+".near.exr",env=b+".env.exr",light=b+".light",far=b+".far");o.append(st)
    return o
def far(st,spp,envspp=10):
    w,h=int(st["W"]*st["scale"]),int(st["H"]*st["scale"]);near=(1400,3300) if abs(st["h"])<900 else(0,0)
    if not os.path.exists(st["far"]):
        p=st["far"]+".job";open(p,"w").write(path.job(st,st["far"]+".t",TX,(w,h),spp,near,light=st["light"],seed=st["i"]+1,**pm()));subprocess.run([W+"/far",p],check=True);os.remove(p);os.replace(st["far"]+".t",st["far"])
        if abs(st["h"])<6e4 and "thru" in st:open(st["light"],"w").write("".join("%.4f %.4f %.4f\n"%(v,v,v) for v in(st["thru"],st["thru"]**.7)))
    if not os.path.exists(st["env"]):p=st["env"]+".job";t=st["env"]+".f";open(p,"w").write(path.job(st,t,TX,(512,256),envspp,(0,0),env=1,**pm()));subprocess.run([W+"/far",p],check=True);a=np.fromfile(t,np.float32).reshape(256,512,7)[...,:3];comp.writexr(st["env"],np.ascontiguousarray(np.minimum(a,50)));os.remove(p);os.remove(t)
def near(sts,all_,spp,threads=None,name="f"):
    fj=os.path.dirname(sts[0]["out"])+f"/{name}.json";json.dump(sts,open(fj,"w"));json.dump([dict(ship=s["ship"],drift=s["drift"],h=s["h"],fwd=s["fwd"],up=s["up"],right=s["right"],ypr=s["ypr"]) for s in all_ if abs(s["h"])<400 and s.get("base",1)],open(fj+".keep","w"));r=subprocess.run([os.environ["BLENDER"],"-b","-P",HERE+"/near.py","--",fj,str(spp)]+([str(threads)] if threads else []),capture_output=True,text=True)
    bad=[l for l in (r.stdout+r.stderr).splitlines() if "Error" in l and "CUEW" not in l or "Traceback" in l or l.startswith(("frame","ice"," "))];return bad
def finish(st,out,q=None,**k):
    w,h=int(st["W"]*st["scale"]),int(st["H"]*st["scale"]);a=np.fromfile(st["far"],np.float32).reshape(h,w,7);lt=[np.array(list(map(float,l.split()))) for l in open(st["light"])]
    im=Image.fromarray(np.uint8(comp.frame(st,a,comp.exr(st["out"]),lt,seed=st["i"],**k)*255+.5));im.save(out,**(dict(quality=93) if q is None else dict(quality=q,method=6)));return im
if __name__=="__main__":
    fmt,n,sc,fs,ns,od=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6];ix=[int(v) for v in sys.argv[7:]] or None;tag=f"{fmt}{n}_{sc:g}";os.makedirs(f"{W}/{tag}",exist_ok=True);os.makedirs(od,exist_ok=True);A=states(fmt,n,sc,tag);B=[A[i] for i in ix] if ix else A;t=time.time()
    q=int(os.environ.get("ORBIT_WEBP","0"));ex="webp" if q else "jpg";B=[s for s in B if not os.path.exists(f"{od}/{s['i']:03d}.{ex}")] # ORBIT_WEBP=quality writes the site's files; whatever exists is kept
    for c in range(0,len(B),9):
        P=B[c:c+9]
        for s in P:far(s,fs)
        [print(l) for l in near(P,A,ns)[:20] if not l.startswith("  ")]
        for s in P:finish(s,f"{od}/{s['i']:03d}.{ex}",q or 92) if q else finish(s,f"{od}/{s['i']:03d}.jpg")
        print("done",c+len(P),"of",len(B),round(time.time()-t),"s",flush=True)
