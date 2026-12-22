# poses for the three quiet moments further down the page: stillpose.py sit|hang|phone ...  -> scene/ck/still_<name>.npz
import sys;sys.path.insert(0,'/root/w/lib');import numpy as np,os
import cheeks as ck;from anim import P,U3
A={
 # on the edge of the page, not looking at anyone
 'sit':P(pel=(-4,0,0),spine=(-16,0,2),chest=(-14,0,3),head=(4,24,8),hl=(-.47,.16,.10),hr=(.20,.50,.27),fl=(-.21,.45,-.12),fr=(.22,.47,-.09),kl=(-.12,1,.5),kr=(.12,1,.5),el=(-1,-.5,.1),er=(1,-.5,-.2),tl=-6,tr=12,earl=.95,earr=.45,claw=1,grip=.4,sad=1.),
 # one arm up, the rest of him given in to gravity
 'hang':P(root=(4,0,-7),spine=(-7,0,3),chest=(-9,0,5),head=(-8,-12,-10),hr=(.47,.16,1.34),er=(1,-.1,-.2),wup=(.9,.1,.3),grip=.9,hl=(-.43,.12,.26),el=(-1,-.6,.1),fl=(-.21,.17,-.22),fr=(.19,.05,-.25),kl=(-.15,1,.2),kr=(.15,1,.2),tl=-24,tr=-34,earl=.9,earr=.7,claw=0,sad=1.),
 # both paws on the phone
 'phone':P(pel=(6,0,0),spine=(4,0,0),chest=(-2,0,0),head=(-45,4,6),hl=(-.155,.53,.40),hr=(.155,.53,.40),el=(-1,-.35,-.45),er=(1,-.35,-.45),fl=(-.24,.46,-.11),fr=(.25,.47,-.12),kl=(-.2,1,.5),kr=(.2,1,.5),tl=-8,tr=6,earl=.95,earr=.60,claw=1,grip=.7,wup=(.8,-.2,.8),sad=1.)}
def make(n):
    parts,h,s=ck.build(A[n],fur=150000);d={f'{k}|{a}':x for k,v in parts.items() for a,x in {'v':v[0],'f':v[1],**{'@'+q:w for q,w in v[2].items()}}.items()};d.update(H=h[0],HC=h[1],HR=h[2],wL=s['wL'],wR=s['wR'],hc=s['hc'],Rh=s['Rh'])
    if n=='hang':
        ex=s['exit']*.1;up=np.array([0,0,1.]);t=np.linspace(0,1,160)**2;w=np.exp(-t*1.1/.03)[:,None];d['cable_pts']=ex+up*(t*1.1)[:,None]+(s['exdir']-up)*w*.03*(t*20).clip(0,1)[:,None]*.6
    np.savez(f'/root/w/scene/ck/still_{n}.npz',**d);print(n,'exit',s['exit'],'wrists',s['wL'],s['wR'],'head',s['hc'],flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]:make(n)
