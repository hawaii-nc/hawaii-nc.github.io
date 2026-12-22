import sys;sys.path.insert(0,'/root/w/lib');import numpy as np,comp
from concurrent.futures import ThreadPoolExecutor
def m(f):
    R=comp.rd(f'/root/w/out/Hd/{f:03d}.exr');h=np.nan_to_num(np.stack([comp.pick(R,k) for k in 'RGBA'],-1))[::4,::4];A=h[...,3];w=A>.6;l=h[...,:3]@np.float32([.2126,.7152,.0722]);return float(l[w].mean())

with ThreadPoolExecutor(3) as e:t=np.array(list(e.map(m,range(121))),np.float32)
np.save('/root/w/scene/herolum.npy',t);print('saved',t.min(),(t<.05).sum())
