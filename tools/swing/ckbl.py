# Cheeks in Blender: materials, mesh and hair loading. Units there are metres (scale .1)
import bpy,sys,numpy as np;sys.path.insert(0,'/root/w/lib')
from mats import *
def mats():
    M={};obj=lambda t:t.n('TexCoord').outputs['Object']
    def scale(t,v,s):x=t.n('VectorMath',operation='MULTIPLY');t.l(v,x.inputs[0]);x.inputs[1].default_value=s;return x.outputs[0]
    t=NT('suit');o=obj(t);p=t.attr('pan');z=t.attr('zone');n1=t.noise(5,5,o,.6);n2=t.noise(60,3,o,.6);g=t.math('LESS_THAN',p,0.);c=t.mixc(g,(.74,.67,.54),(.78,.125,.012));a=t.math('ABSOLUTE',p);seam=t.math('LESS_THAN',a,.0045);st=t.math('MULTIPLY',t.math('LESS_THAN',t.math('ABSOLUTE',t.math('SUBTRACT',a,.017)),.0022),t.math('GREATER_THAN',t.noise(75,0,o),.46))
    c=t.mixc(t.math('MULTIPLY',seam,.55),c,(.10,.05,.03));c=t.mixc(t.math('MULTIPLY',st,.5),c,(.85,.80,.70));c=t.mixc(1,c,t.ramp(n1,[(.25,(.66,.62,.58)),(.55,(1,1,1)),(.8,(1.12,1.1,1.06))]),'MULTIPLY');c=t.mixc(.35,c,t.ramp(n2,[(.3,(.8,.8,.8)),(.7,(1.1,1.1,1.1))]),'MULTIPLY')
    w1=t.n('TexWave',wave_type='BANDS',bands_direction='X');t.l(o,w1.inputs[0]);w1.inputs['Scale'].default_value=26;w2=t.n('TexWave',wave_type='BANDS',bands_direction='Z');t.l(o,w2.inputs[0]);w2.inputs['Scale'].default_value=26;wv=t.math('ADD',w1.outputs[1],w2.outputs[1]);x=t.bsdf(c,.78,0,.25,Sheen_Weight=.25,Sheen_Roughness=.45);h=t.math('ADD',t.math('MULTIPLY',wv,.10),t.math('ADD',t.math('MULTIPLY',n2,.8),t.math('MULTIPLY',seam,-1.6)));t.l(t.bump(h,.35,.0006),x.inputs['Normal']);M['suit']=t.done(x)
    def cloth(n,c,sc=40,r=.85,sheen=.3,bs=.5,dir_='Z',bd=.0006):
        t=NT(n);o=obj(t);w=t.n('TexWave',wave_type='BANDS',bands_direction=dir_);t.l(o,w.inputs[0]);w.inputs['Scale'].default_value=sc;q=t.noise(12,4,o);x=t.bsdf(t.mixc(1,c,t.ramp(q,[(.3,(.7,.7,.7)),(.7,(1.15,1.15,1.15))]),'MULTIPLY'),r,0,.3,Sheen_Weight=sheen);t.l(t.bump(t.math('ADD',w.outputs[1],t.math('MULTIPLY',q,.6)),bs,bd),x.inputs['Normal']);return t.done(x)
    M['knit']=cloth('knit',(.060,.055,.050),120,.95,.7,.5,'DIAGONAL',.0005);M['web']=cloth('web',(.034,.034,.036),45,.7,.15,.5,'DIAGONAL');M['strapo']=cloth('strapo',(.74,.115,.012),45,.7,.15,.4,'DIAGONAL');M['gstrap']=cloth('gstrap',(.040,.038,.036),50,.8,.2,.6,'Z');M['patch']=cloth('patch',(.030,.032,.036),70,.9,.4,.7,'DIAGONAL');M['heart']=cloth('heart',(.80,.72,.58),75,.85,.4,.8,'DIAGONAL')
    def met(n,c,r,sc=.35):t=NT(n);o=obj(t);q=t.noise(14,5,o,.7);x=t.bsdf(c,t.math('ADD',r-.06,t.math('MULTIPLY',q,sc)),1.,.5);t.l(t.bump(t.noise(70,2,o),.12,.0002),x.inputs['Normal']);return t.done(x)
    M['steel']=met('ck_steel',(.56,.56,.57),.20);M['brass']=met('brass',(.50,.33,.13),.22);M['anod']=met('anod',(.78,.17,.02),.24)
    t=NT('cable');o=obj(t);w=t.n('TexWave',wave_type='BANDS',bands_direction='DIAGONAL');t.l(o,w.inputs[0]);w.inputs['Scale'].default_value=60;x=t.bsdf((.50,.50,.51),.30,1.);t.l(t.bump(w.outputs[1],.8,.0006),x.inputs['Normal']);M['cable']=t.done(x)
    t=NT('leather');o=obj(t);q=t.noise(9,6,o,.65);vo=t.n('TexVoronoi');t.l(o,vo.inputs['Vector']);vo.inputs['Scale'].default_value=60;x=t.bsdf(t.ramp(q,[(.3,(.075,.035,.017)),(.6,(.15,.075,.036)),(.8,(.28,.17,.095))]),.48,0,.4);t.l(t.bump(t.math('ADD',vo.outputs[0],t.math('MULTIPLY',q,.7)),.35,.0005),x.inputs['Normal']);M['leather']=t.done(x)
    t=NT('boot');o=obj(t);q=t.noise(7,6,o,.7);f=t.noise(45,3,o,.6);ge=t.n('NewGeometry');sc_=t.math('MULTIPLY',t.math('GREATER_THAN',t.noise(22,4,o,.75),.60),.55);x=t.bsdf(t.mixc(sc_,t.ramp(q,[(.3,(.070,.034,.018)),(.7,(.155,.080,.040))]),(.36,.27,.19)),.55,0,.35);t.l(t.bump(t.math('ADD',t.math('MULTIPLY',f,.5),q),.4,.0007),x.inputs['Normal']);M['boot']=t.done(x)
    def pl(n,c,r,s=.5):t=NT(n);o=obj(t);q=t.noise(20,4,o,.7);x=t.bsdf(t.mixc(t.math('MULTIPLY',t.math('GREATER_THAN',q,.62),.4),c,tuple(min(1,v*2+.08) for v in c)),r,0,s);t.l(t.bump(t.noise(90,2,o),.2,.0002),x.inputs['Normal']);return t.done(x)
    M['sole']=pl('sole',(.032,.030,.028),.75,.3);M['rubber']=pl('ck_rubber',(.022,.022,.023),.55,.4);M['shell']=pl('shell',(.74,.69,.59),.38)
    t=NT('paw');o=obj(t);q=t.noise(16,4,o);x=t.bsdf(t.ramp(q,[(.3,(.60,.27,.20)),(.7,(.74,.40,.30))]),.48,0,.4,Subsurface_Weight=.35,Subsurface_Scale=.004);t.sv(x.inputs['Subsurface Radius'],(1.,.35,.2)) ;t.l(t.bump(t.noise(70,3,o),.3,.0003),x.inputs['Normal']);M['paw']=t.done(x)
    t=NT('nose');o=obj(t);x=t.bsdf((.62,.24,.20),.30,0,.5,Subsurface_Weight=.3,Subsurface_Scale=.002,Coat_Weight=.5,Coat_Roughness=.15);t.l(t.bump(t.noise(120,2,o),.25,.0002),x.inputs['Normal']);M['nose']=t.done(x)
    t=NT('skin');x=t.bsdf(t.attr('col','Color'),.9,0,.1);M['skin']=t.done(x)
    t=NT('ear');i=t.attr('inn');x=t.bsdf(t.mixc(i,(.62,.30,.23),(.23,.11,.06)),.6,0,.3);tr=t.n('BsdfTranslucent');t.sv(tr.inputs[0],(.85,.30,.17));M['ear']=t.done(t.mixs(.38,x.outputs[0],tr.outputs[0]))
    t=NT('eye');x=t.bsdf((.010,.0055,.004),.02,0,.5,Coat_Weight=1.,Coat_Roughness=.0,IOR=1.42);M['eye']=t.done(x);M['lidm']=(lambda t:t.done(t.bsdf((.035,.018,.014),.35,0,.5,Coat_Weight=.6)))(NT('lidm'));M['whisk']=(lambda t:t.done(t.bsdf((.75,.70,.62),.35,0,.5)))(NT('whisk'));M['gin']=(lambda t:t.done(t.bsdf((.30,.13,.035),.4,0,.5)))(NT('gin'))
    t=NT('lens');gl=t.n('BsdfGlossy');gl.inputs[0].default_value=(1.,.86,.62,1);gl.inputs['Roughness'].default_value=.03;tp=t.n('BsdfTransparent');tp.inputs[0].default_value=(.90,.50,.14,1);lw=t.n('LayerWeight');lw.inputs[0].default_value=.35;M['lens']=t.done(t.mixs(t.math('ADD',.22,t.math('MULTIPLY',lw.outputs[0],.75)),tp.outputs[0],gl.outputs[0]))
    t=NT('led');e=t.n('Emission');e.inputs[0].default_value=(1,.35,.05,1);e.inputs[1].default_value=6;M['led']=t.done(e)
    t=NT('fur');hi=t.n('HairInfo');b=t.n('BsdfHairPrincipled');b.model='CHIANG';b.parametrization='COLOR';c=t.attr('hcol','Color');t.l(t.mixc(t.math('MULTIPLY',hi.outputs['Intercept'],.42),t.mixc(1,c,(.80,.72,.64),'MULTIPLY'),t.mixc(1,c,(1.25,1.22,1.12),'MULTIPLY')),b.inputs['Color']);b.inputs['Roughness'].default_value=.34;b.inputs['Radial Roughness'].default_value=.45;b.inputs['Coat'].default_value=.1;b.inputs['Random Roughness'].default_value=.3;M['fur']=t.done(b)
    return M
FLAT={'steel':28,'web':40,'patch':35,'heart':35,'strapo':40,'sole':40,'anod':35,'shell':40,'brass':40,'leather':45,'rubber':40}
def tomesh(name,v,f,at,mat):
    import math;me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',np.asarray(f,np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3)
    for k,a in at.items():
        if a.ndim==1:x=me.attributes.new(k,'FLOAT','POINT');x.data.foreach_set('value',a.astype(np.float32))
        elif a.shape[1]==3:x=me.attributes.new(k,'FLOAT_COLOR','POINT');x.data.foreach_set('color',np.c_[a,np.ones(len(a))].astype(np.float32).ravel())
    me.materials.append(mat);me.update(calc_edges=True);me.validate();me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if name.split('.')[0] in FLAT:me.set_sharp_from_angle(angle=math.radians(FLAT[name.split('.')[0]]))
    return me
def hair(name,H,C,R,mat):
    n,m,_=H.shape;cv=bpy.data.hair_curves.new(name);cv.add_curves([m]*n);cv.points.foreach_set('position',H.astype(np.float32).ravel());t=np.linspace(0,1,m)[None];r=(R[:,None]*(1-.72*t**1.5)).astype(np.float32).ravel();a=cv.attributes.get('radius') or cv.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',r);c=cv.attributes.new('hcol','FLOAT_COLOR','CURVE');c.data.foreach_set('color',np.c_[C,np.ones(n)].astype(np.float32).ravel());cv.materials.append(mat);return cv
def warmfur(c): # the grade pulls saturated yellow towards lemon, so the gold starts further into orange; white and grey fur are left alone
    c=np.array(c,np.float32);m=c.max(-1);k=np.clip((1-c.min(-1)/np.maximum(m,1e-4)-.35)/.45,0,1);c[...,1]*=1-.27*k;c[...,2]*=1-.10*k;c[...,0]*=1+.04*k;return c
def load(path,M,coll,name='ck'):
    d=np.load(path);P={}
    for k in d.files:
        if '|' in k:a,b=k.split('|');P.setdefault(a,{})[b]=d[k]
    e=bpy.data.objects.new(name,None);coll.objects.link(e);e.scale=(.1,)*3;obs=[]
    for k,p in P.items():
        o=bpy.data.objects.new(f'{name}_{k}',tomesh(k,p['v'],p['f'],{q[1:]:a for q,a in p.items() if q[0]=='@'},M[k]));o.parent=e;coll.objects.link(o);obs.append(o)
    if 'H' in d.files:o=bpy.data.objects.new(name+'_fur',hair(name+'_fur',d['H'],warmfur(d['HC']),d['HR'],M['fur']));o.parent=e;coll.objects.link(o);obs.append(o)
    return e,obs,d
