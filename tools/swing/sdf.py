import sys
if sys.version_info[:2]==(3,13):sys.path.append("/root/w/blib") # inside Blender
import numpy as np
from skimage.measure import marching_cubes
def grid(lo,hi,h):
    ax=[np.arange(a,b+h,h,dtype=np.float32) for a,b in zip(lo,hi)];return np.stack(np.meshgrid(*ax,indexing='ij'),-1),ax
def mc(f,lo,h,level=0.):
    v,fa,n,_=marching_cubes(f,level,spacing=(h,)*3);return v+np.array(lo),fa[:,::-1]
def L(p):return np.sqrt((p*p).sum(-1))
def rbox(p,c,b,r):q=np.abs(p-np.float32(c))-np.float32(b)+r;return L(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def sph(p,c,r):return L(p-np.float32(c))-r
def ell(p,c,r):r=np.float32(r);q=p-np.float32(c);k0=L(q/r);k1=L(q/(r*r));return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(p,a,b,r0,r1=None):
    a,b=np.float32(a),np.float32(b);r1=r0 if r1 is None else r1;ab=b-a;t=np.clip(((p-a)@ab)/(ab@ab),0,1);return L(p-a-t[...,None]*ab)-(r0+(r1-r0)*t)
def cyl(p,c,ax,r,h):
    q=p-np.float32(c);a=np.abs(q[...,ax])-h;o=[i for i in range(3) if i!=ax];d=np.hypot(q[...,o[0]],q[...,o[1]])-r;return np.minimum(np.maximum(a,d),0)+np.hypot(np.maximum(a,0),np.maximum(d,0))
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
