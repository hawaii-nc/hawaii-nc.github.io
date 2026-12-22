"""Quick look at the far scene alone.  python3 shot.py out.jpg exposure key=value ...   (values are space separated, quoted)"""
import sys,os,subprocess,numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__));import grade
W=os.environ.get("ORBIT_WORK",".");J=dict(tex=W+"/tl",pw="3072",mw="2048",ri="1.2",ro="2.72",suna="0.9877 0 0.156",sunacol="1.0 .80 .57",sunarad=".0135",sunb="0.95 -0.17 0.24",sunbcol=".12 .16 .22",sunbrad=".0016",tanw=".36",res="960 540",spp="8",up="0 0 1",moon="9 9 9",moonr=".06",near="0 0")
def far(k,out):
    j=dict(J);j.update(k);j["out"]=out;p=out+".job";open(p,"w").write("\n".join(f"{a} {b}" for a,b in j.items()));subprocess.run([W+"/far",p],check=True);w,h=map(int,j["res"].split());a=np.fromfile(out,np.float32).reshape(h,w,7);os.remove(out);os.remove(p);return a,j
if __name__=="__main__":
    k=dict(a.split("=",1) for a in sys.argv[3:]);star=float(k.pop("stars","1"));gl=float(k.pop("glare","1"));a,j=far(k,sys.argv[1]+".f32");w,h=map(int,j["res"].split());v=lambda s:np.array([float(x) for x in s.split()])
    s=grade.stars(w,h,v(j["fwd"]),v(j["up"]),float(j["tanw"]));lin=a[...,:3]+a[...,3:6]+s*a[...,6:]*star;Image.fromarray(np.uint8(grade.finish(lin,float(sys.argv[2]),gl=gl)*255+.5)).save(sys.argv[1],quality=92)
