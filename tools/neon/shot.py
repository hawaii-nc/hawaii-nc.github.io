"""The camera move, as key points along one unbroken take: k = 0..1 -> position, look direction, lens."""
import numpy as np
# k, x, y, z, yaw (deg, + turns right), pitch (deg), roll, horizontal field of view (deg)
KEYS=np.array([
 (.00,  .0,-11.6,217.42, -3.5, -2.6, 0.0,58),
 (.10,  .2, -6.5,217.46, -3.3, -3.0, 0.0,58),
 (.20,  .6,  5.0,217.8 , -3.0, -5.0, 0.0,60),
 (.29,  .4, 22.0,218.8 , -3.0,-15.0, 0.4,63),
 (.38, -1.0, 52.0,209.0, -4.0,-25.0, 1.2,65),
 (.48, -4.5,112.0,170.0, -3.0,-25.0, 2.2,66),
 (.57, -7.0,194.0,106.0,  2.0,-19.0,-1.4,66),
 (.66, -3.0,284.0, 50.0,  4.0,-11.0,-2.6,66),
 (.74,  4.0,368.0, 20.0,  1.0, -4.5,-1.4,65),
 (.82,  9.0,446.0,  9.5, -5.0, -0.6, 0.8,65),
 (.91, 24.0,548.0,  7.2,-16.0,  2.6, 1.0,68),
 (1.0, 44.0,636.0,  8.0,-27.0,  5.0, 0.0,72)],"f8")
def at(k):
    """Catmull-Rom through the keys (finite differences on uneven spacing), so speed never jumps."""
    T=KEYS[:,0];P=KEYS[:,1:];n=len(T);m=np.zeros_like(P);h=np.diff(T)[:,None];d=np.diff(P,axis=0)/h
    m[1:-1]=(d[:-1]*h[1:]+d[1:]*h[:-1])/(h[:-1]+h[1:]);m[0]=d[0]*.4;m[-1]=d[-1]*.25
    i=int(np.clip(np.searchsorted(T,k)-1,0,n-2));H=h[i,0];t=(np.clip(k,0,1)-T[i])/H;t2=t*t;t3=t2*t
    return (2*t3-3*t2+1)*P[i]+(t3-2*t2+t)*H*m[i]+(-2*t3+3*t2)*P[i+1]+(t3-t2)*H*m[i+1]
def ease(k,ks,vs):
    """One smooth curve through a few values, flat at both ends."""
    T=np.array(ks,"f8");P=np.array(vs,"f8");h=np.diff(T);d=np.diff(P)/h;m=np.zeros_like(P);m[1:-1]=np.where(d[:-1]*d[1:]>0,2*d[:-1]*d[1:]/np.where(d[:-1]+d[1:]==0,1,d[:-1]+d[1:]),0)
    k=float(np.clip(k,T[0],T[-1]));i=int(np.clip(np.searchsorted(T,k)-1,0,len(T)-2));H=h[i];t=(k-T[i])/H;t2=t*t;t3=t2*t
    return float((2*t3-3*t2+1)*P[i]+(t3-2*t2+t)*H*m[i]+(-2*t3+3*t2)*P[i+1]+(t3-t2)*H*m[i+1])
def tall(k,a):
    """The same take framed for a phone. It starts further right on the deck, so the tower stands behind the drone, joins the main path
    before the edge, and turns to the skyline sooner at the end, so the city fills the narrow frame."""
    x,y,z,yaw,pit,roll,fov=a
    return (x+ease(k,[0,.10,.20,.25],[11,6.2,.9,0]),y+ease(k,[0,.10,.20,.25],[6.6,4.2,1.2,0]),z+ease(k,[0,.20],[-.25,0]),
        yaw+ease(k,[0,.10,.20,.30,.42,.70,.82,.91,1],[-17.5,-8.5,0,1.5,0,0,-11,-12,-4.5]),
        pit*ease(k,[0,.3,.5,.8,1],[1,.86,.80,1,1])+ease(k,[0,.10,.20,.30,.50,.70,.84,.92,1],[8.6,8.2,5,.5,.3,0,2.5,3,3]),roll,ease(k,[0,.12,.3,.5,.8,1],[42,43,44,45,45,46]))
