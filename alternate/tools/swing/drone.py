# his companion: a palm-sized quadcopter. Units dm, +y forward
import sys;sys.path.insert(0,'/root/w/lib');import numpy as np
from cheeks import *
def drone():
    B=Bag();I=np.eye(3);lo=(-.5,-.62,-.30);p,_=grid(lo,(.5,.62,.34),.012);f=ell(p,(0,0,.02),(.235,.36,.125));f=smin(f,rbox(p,(0,-.05,.05),(.12,.24,.10),.06),.05);f=smax(f,-ell(p,(0,.36,-.03),(.10,.09,.075)),.03);v,fa=mc(f,lo,.012);pan=np.where(np.abs(v[:,0])<.075,-1.,1.)*np.where(v[:,2]>.02,1,1);pan=np.minimum(pan,1);sg=(np.abs(v[:,0])-.082);sg=np.where(v[:,2]<-.055,-.5,sg);B.add('dshell',v,fa,pan=sg)
    z=np.array([0,.355,-.035]);R=frame(np.array([0,1.,-.12]));B.add('rubber',*lathe(R,z,[(0,-.05),(.066,-.05),(.070,.02),(.058,.034),(.044,.028)],36));B.add('eye',*lathe(R,z,[(.047*np.sin(a),.012+.022*np.cos(a)) for a in np.linspace(1.57,0,10)],36));B.add('anod',*lathe(R,z,[(.058,.030),(.071,.024),(.073,.012),(.070,.008)],36))
    for i,(x,y) in enumerate(((-1,1),(1,1),(1,-1),(-1,-1))):
        e=np.array([x*.56,y*.52,.055]);s=np.array([x*.16,y*.16,.03]);t=np.linspace(0,1,12)[:,None];c=s+(e-s)*t;nr=np.tile([0,0,1.],(12,1));a=ribbon(c,nr,np.linspace(.085,.055,12),.030);B.add('carbon',a[0]-[0,0,.015],a[1]);B.add('shell',*cylm(I,e+[0,0,.0],.062,.028,30));B.add('anod',*cylm(I,e+[0,0,.052],.056,.024,30));B.add('steel',*cylm(I,e+[0,0,.088],.014,.014,12));B.add('led',*cylm(I,e+[0,0,-.034],.016,.006,14))
        leg=np.linspace(0,1,8)[:,None];B.add('rubber',*tube(e+[0,0,-.03]+np.array([x*.05,y*.03,-.20])*leg,np.linspace(.020,.012,8),8))
        r=np.linspace(.05,.46,9);th=np.linspace(0,2*np.pi,73)[:-1];V=np.array([[(e[0]+q*np.cos(a),e[1]+q*np.sin(a),e[2]+.100) for a in th] for q in r]).reshape(-1,3);m,n=len(r),72;ii,j=np.meshgrid(np.arange(m-1),np.arange(n),indexing='ij');k=np.stack([ii*n+j,(ii+1)*n+j,(ii+1)*n+(j+1)%n,ii*n+(j+1)%n],-1).reshape(-1,4);al=np.array([[.5+.5*np.cos(2*(a+i))for a in th] for q in r]).ravel();rr=np.repeat(r/.46,n);B.add('prop',V,np.r_[k[:,[0,1,2]],k[:,[0,2,3]]],al=al,rr=rr)
    B.add('rubber',*tube(np.array([[.06,-.28,.08],[.075,-.36,.20],[.08,-.38,.33]]),.010,8));B.add('rubber',*tube(np.array([[-.06,-.28,.08],[-.075,-.36,.20],[-.08,-.38,.33]]),.010,8));B.add('web',*rb(I,np.array([0,-.12,.125]),(.13,.030,.012),.006));B.add('steel',*rb(I,np.array([.06,-.12,.140]),(.020,.034,.005),.003))
    # a small plate with the same bolted heart is on the lid
    return B.out()
if __name__=='__main__':
    d=drone();np.savez('/root/w/scene/drone.npz',**{f'{k}|{a}':x for k,v in d.items() for a,x in {'v':v[0],'f':v[1],**{'@'+q:w for q,w in v[2].items()}}.items()});print({k:len(v[1]) for k,v in d.items()})
