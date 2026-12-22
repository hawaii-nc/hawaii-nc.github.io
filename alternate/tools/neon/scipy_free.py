import numpy as np
def bilinear(xs,ys,z,x,y):
    """z(y,x) sampled at points; 0 outside."""
    x=np.asarray(x,"f8");y=np.asarray(y,"f8");i=(x-xs[0])/(xs[1]-xs[0]);j=(y-ys[0])/(ys[1]-ys[0]);ok=(i>=0)&(j>=0)&(i<len(xs)-1.001)&(j<len(ys)-1.001)
    i=np.clip(i,0,len(xs)-1.001);j=np.clip(j,0,len(ys)-1.001);a=i.astype(int);b=j.astype(int);u=i-a;v=j-b
    return np.where(ok,(z[b,a]*(1-u)+z[b,a+1]*u)*(1-v)+(z[b+1,a]*(1-u)+z[b+1,a+1]*u)*v,0)
