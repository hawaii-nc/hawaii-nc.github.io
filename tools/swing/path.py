# The move, shared by the city plate, the Cheeks layer and the comp. Street frame in metres, +Y uptown. pose(f,fmt) for any float frame f.
import numpy as np
N=121
PERCH=np.array([100.6,489.0,154.0]);PIV=np.array([88.,738.,266.]);RAD=252.5
K=dict(sit=16,tip=24,taut=36,low=60,rel=82,apex=108)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def pch(x,xs,ys): # monotone-ish smooth interpolation (Catmull-Rom on uneven keys)
    xs=np.asarray(xs,float);ys=np.asarray(ys,float);d=np.gradient(ys,xs,axis=0) if ys.ndim==1 else np.stack([np.gradient(ys[:,i],xs) for i in range(ys.shape[1])],1)
    x=np.clip(x,xs[0],xs[-1]);i=min(max(np.searchsorted(xs,x,side='right')-1,0),len(xs)-2);h=xs[i+1]-xs[i];t=(x-xs[i])/h
    return (2*t**3-3*t*t+1)*ys[i]+(t**3-2*t*t+t)*h*d[i]+(-2*t**3+3*t*t)*ys[i+1]+(t**3-t*t)*h*d[i+1]
TH0,TH1=np.radians(-59.6),np.radians(52.)
def ang(f): # swing angle by frame: quick, but with extra frames where the traffic is close
    return pch(f,[K['taut'],42,48,54,60,66,72,77,K['rel']],[TH0,np.radians(-46),np.radians(-29),np.radians(-13.5),np.radians(0),np.radians(13.5),np.radians(28),np.radians(40.5),TH1])
def arc(f):
    a=ang(f);return PIV+RAD*np.array([0,np.sin(a),-np.cos(a)])
def lane(y):return np.interp(y,[489,520,600,738,860,960,1040],[100.6,97.5,91.0,87.2,85.0,84.0,83.0])
def hero(f):
    """root position (his middle)"""
    if f<=K['sit']:return PERCH.copy()
    A=arc(K['taut'])
    if f<K['taut']:
        k=[K['sit'],19,21.5,K['tip'],28,32,K['taut'],K['taut']+3];b=arc(K['taut']+3)
        p=[PERCH,PERCH+[-.02,.03,.004],PERCH+[-.05,.13,.0],PERCH+[-.15,.55,-.16],PERCH+[-.6,3.2,-2.6],PERCH+[-1.6,13.,-9.0],np.array([lane(A[1]),A[1],A[2]]),np.array([lane(b[1]),b[1],b[2]])]
        return pch(f,k,np.array(p))
    if f<=K['rel']:p=arc(f);p[0]=lane(p[1]);return p
    a,b=arc(K['rel']-2),arc(K['rel']);v=(b-a)/2;p=b.copy();p[0]=lane(b[1]);T=K['apex']-K['rel'];t=min((f-K['rel'])/T,1.);e=max(0,f-K['apex'])
    end=np.array([82.,1032.,206.]);p0=p;v0=np.array([-.05,v[1],v[2]])*T;h=t;q=(2*h**3-3*h*h+1)*p0+(h**3-2*h*h+h)*v0+(-2*h**3+3*h*h)*end+(h**3-h*h)*np.array([-1.,16.,3.])
    return q+np.array([-.05,.75,.12])*e/ (1+.12*e)
def pose(f,fmt='d'):
    """camera: position, look-at, roll (deg), lens (mm on a 36 mm wide / 24 mm-wide-tall sensor), shutter (frames)"""
    p=hero(f);tall=fmt=='p'
    # offset from Cheeks in metres, aim point, roll, lens
    k=[0,16,22,25,30,36,46,60,72,82,95,108,120]
    if tall:
        off=pch(f,k,np.array([[-.075,-.56,.24],[-.07,-.51,.215],[-.06,-.52,.23],[-.04,-.46,.36],[.01,-.48,.52],[.0,-.80,.36],[.08,-.90,.24],[.16,-.90,.18],[.08,-.92,.06],[-.04,-.88,-.04],[-.10,-.86,.06],[-.12,-.86,.15],[-.12,-.875,.16]]))
        pit=pch(f,[0,16,22,25,30,36,46,54,60,72,82,95,108,120],[-12,-13,-19,-42,-58,-34,-15,-6,-1.5,9,12,-4,-10,-10.5]);yaw=pch(f,[0,16,24,36,60,82,108,120],[1,1,2.5,3,0,-.5,-3,-3.5]);lens=pch(f,[0,16,30,60,82,108,120],[24,24.5,23.5,22,23,25,25])
    else:
        off=pch(f,k,np.array([[-.155,-.60,.205],[-.150,-.535,.18],[-.125,-.54,.20],[-.08,-.47,.34],[-.01,-.48,.50],[.0,-.72,.32],[.12,-.80,.20],[.22,-.80,.145],[.10,-.82,.04],[-.08,-.78,-.05],[-.22,-.76,.05],[-.27,-.78,.115],[-.28,-.795,.125]]))
        pit=pch(f,[0,16,22,25,30,36,46,54,60,72,82,95,108,120],[-8.5,-9.5,-16,-40,-58,-33,-13,-5,-.5,9,12,-3,-8.5,-9]);yaw=pch(f,[0,16,24,36,60,82,108,120],[2.5,2.5,3,3,-1.5,-1,-3,-3.5]);lens=pch(f,[0,16,30,60,82,108,120],[22.5,23,21.5,19,20.5,23,23])
    roll=pch(f,[0,22,30,38,48,60,72,82,96,108,120],[0,0,-3,-8,-7,3,8,5,-3,-1,0]);c=p+off
    y,pt=np.radians(yaw),np.radians(pit);d=np.array([-np.sin(y)*np.cos(pt),np.cos(y)*np.cos(pt),np.sin(pt)]) # yaw to the west is positive
    sh=float(np.interp(f,[0,18,26,36,44,60,76,84,98,120],[.4,.35,.36,.40,.42,.46,.42,.42,.45,.5]));return dict(c=c,d=d,roll=roll,lens=float(lens),sh=sh,p=p)
def tau(f): # world time for traffic, seconds
    return float(np.interp(f,[0,16,36,60,84,120],[0,1.6,4.0,6.6,9.2,13.]))
def basis(q):
    d=q['d']/np.linalg.norm(q['d']);r=np.cross(d,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,d);a=np.radians(q['roll']);return r*np.cos(a)+u*np.sin(a),u*np.cos(a)-r*np.sin(a),-d
if __name__=='__main__':
    for f in range(0,121,6):h=hero(f);print(f,h.round(1),(np.linalg.norm(hero(f+.5)-hero(f-.5))).round(2))
