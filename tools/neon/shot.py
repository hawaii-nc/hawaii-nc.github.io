"""The camera move, as key points along one unbroken take: k = 0..1 -> position, look direction, lens."""
import numpy as np
# k, x, y, z, yaw (deg, + turns right), pitch (deg), roll, horizontal field of view (deg)
KEYS=np.array([
 (.00,  .0,-11.6,217.42, -3.5, -2.6, 0.0,58),
 (.10,  .2, -6.5,217.46, -3.3, -3.0, 0.0,58),
 (.20,  .6,  5.0,217.8 , -3.0, -5.0, 0.0,60),
 (.29,  .4, 22.0,218.8 , -3.0,-17.0, 0.4,63),
 (.38, -1.0, 52.0,209.0, -4.0,-33.0, 1.2,65),
 (.48, -4.5,112.0,170.0, -3.0,-32.0, 2.2,66),
 (.57, -7.0,194.0,106.0,  2.0,-24.0,-1.4,66),
 (.66, -3.0,284.0, 50.0,  4.0,-15.0,-2.6,66),
 (.74,  4.0,368.0, 20.0,  1.0, -7.0,-1.4,65),
 (.82,  7.0,444.0,  9.0, -5.0, -2.4, 0.8,64),
 (.91, 10.0,528.0,  5.4,-13.0,  0.9, 1.0,62),
 (1.0, 11.0,588.0,  4.6,-17.0,  3.0, 0.0,62)],"f8")
def at(k):
    """Catmull-Rom through the keys (finite differences on uneven spacing), so speed never jumps."""
    T=KEYS[:,0];P=KEYS[:,1:];n=len(T);m=np.zeros_like(P);h=np.diff(T)[:,None];d=np.diff(P,axis=0)/h
    m[1:-1]=(d[:-1]*h[1:]+d[1:]*h[:-1])/(h[:-1]+h[1:]);m[0]=d[0]*.4;m[-1]=d[-1]*.25
    i=int(np.clip(np.searchsorted(T,k)-1,0,n-2));H=h[i,0];t=(np.clip(k,0,1)-T[i])/H;t2=t*t;t3=t2*t
    return (2*t3-3*t2+1)*P[i]+(t3-2*t2+t)*H*m[i]+(-2*t3+3*t2)*P[i+1]+(t3-t2)*H*m[i+1]
def tall(k,a):
    """The same path framed for a phone: narrower across, much taller, turned to keep Diamond Head and the drone in the picture."""
    x,y,z,yaw,pit,roll,fov=a;i=lambda p,q:float(np.interp(k,p,q))
    return x,y,z,yaw+i([0,.12,.3,.42,.74,.9,1],[7.5,6.5,2,0,0,5,8]),pit*i([0,.3,.5,.8,1],[1,.86,.80,1,1])+i([0,.2,.8,1],[1.2,.5,0,2.5]),roll,i([0,.3,.5,.8,1],[43,44,45,44,43])
