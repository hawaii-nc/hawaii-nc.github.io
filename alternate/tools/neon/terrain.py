"""Cut Oahu out of the USGS 3DEP 1/3 arc-second DEM and turn it into the local frame the film uses.
   python3 terrain.py USGS_13_n22w158.tif out.npz
   Local frame: origin = the landing platform, +Y looks at Diamond Head's summit, +X to its right (toward the open sea), metres."""
import sys,numpy as np,tifffile
from scipy.ndimage import map_coordinates,gaussian_filter
LAT0,LON0=21.2735,-157.8385                 # the reef off Waikiki: in this future the city has grown out onto it
DH=(21.2596,-157.8118)                      # Diamond Head's highest rim point (Leahi), refined from the data below
def load(path):
    with tifffile.TiffFile(path) as t:
        p=t.pages[0];s=p.tags["ModelPixelScaleTag"].value;o=p.tags["ModelTiepointTag"].value
        a=t.asarray().astype("f4")
    a[a<-1000]=0
    return a,o[3],o[4],s[0],s[1]
def main(src,out):
    a,lon0,lat0,sx,sy=load(src)
    KX=np.cos(np.radians(LAT0))*111320.0;KY=110700.0
    px=lambda la,lo:((lat0-la)/sy,(lo-lon0)/sx)
    # find the true summit near the nominal point
    r,c=px(*DH);r,c=int(r),int(c);w=a[r-90:r+90,c-90:c+90];i=np.unravel_index(w.argmax(),w.shape)
    la=lat0-(r-90+i[0])*sy;lo=lon0+(c-90+i[1])*sx
    e=(lo-LON0)*KX;n=(la-LAT0)*KY;d=np.hypot(e,n);b=np.arctan2(e,n)
    print("summit %.1f m at %.5f,%.5f  distance %.0f m  bearing %.1f"%(w.max(),la,lo,d,np.degrees(b)))
    def grid(x0,x1,y0,y1,step,sm=0):
        xs=np.arange(x0,x1+1,step);ys=np.arange(y0,y1+1,step);X,Y=np.meshgrid(xs,ys)
        E=X*np.cos(b)+Y*np.sin(b);N=-X*np.sin(b)+Y*np.cos(b)
        rr=(lat0-(LAT0+N/KY))/sy;cc=((LON0+E/KX)-lon0)/sx
        z=map_coordinates(a,[rr,cc],order=1,mode="constant",cval=0)
        return xs.astype("f4"),ys.astype("f4"),(gaussian_filter(z,sm) if sm else z).astype("f4")
    n=grid(-5200,2600,-1200,6800,14);f=grid(-15000,4000,-3000,17000,50)
    np.savez_compressed(out,nx=n[0],ny=n[1],nz=n[2],fx=f[0],fy=f[1],fz=f[2],bearing=b)
main(*sys.argv[1:3])
