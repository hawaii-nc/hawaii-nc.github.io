import bpy
class NT:
    """tiny helper for node graphs"""
    def __init__(s,name):
        m=bpy.data.materials.new(name);m.use_nodes=True;s.m=m;s.t=m.node_tree;s.t.nodes.clear();s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s,k,**kw):
        x=s.t.nodes.new('ShaderNode'+k)
        for a,b in kw.items():setattr(x,a,b)
        return x
    def l(s,a,b):s.t.links.new(a,b);return b
    def sv(s,sock,v):
        if hasattr(v,'is_output') or hasattr(v,'links') and not isinstance(v,(tuple,list,float,int)):s.l(v,sock)
        else:
            if sock.type=='RGBA' and isinstance(v,(tuple,list)) and len(v)==3:v=(*v,1)
            sock.default_value=v
    def math(s,op,a,b=0.,c=None,clamp=False):
        x=s.n('Math',operation=op,use_clamp=clamp);s.sv(x.inputs[0],a);s.sv(x.inputs[1],b)
        if c is not None:s.sv(x.inputs[2],c)
        return x.outputs[0]
    def mixc(s,f,a,b,mode='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=mode);s.sv(x.inputs[0],f);s.sv(x.inputs[6],a);s.sv(x.inputs[7],b);return x.outputs[2]
    def attr(s,name,o='Fac'):return s.n('Attribute',attribute_name=name).outputs[o]
    def img(s,path,uv=None,cs='Non-Color',interp='Linear',ext='REPEAT'):
        x=s.n('TexImage');x.image=bpy.data.images.load(path,check_existing=True);x.image.colorspace_settings.name=cs;x.interpolation=interp;x.extension=ext
        if uv:s.l(uv,x.inputs[0])
        return x
    def uv(s,scale=None):
        u=s.n('UVMap').outputs[0]
        if scale is None:return u
        x=s.n('VectorMath',operation='MULTIPLY');s.l(u,x.inputs[0]);x.inputs[1].default_value=scale;return x.outputs[0]
    def noise(s,scale,detail=3,vec=None,rough=.5,dim='3D'):
        x=s.n('TexNoise',noise_dimensions=dim);x.inputs['Scale'].default_value=scale;x.inputs['Detail'].default_value=detail;x.inputs['Roughness'].default_value=rough
        if vec:s.l(vec,x.inputs['Vector'])
        return x.outputs[0]
    def ramp(s,f,stops):
        x=s.n('ValToRGB');s.sv(x.inputs[0],f);e=x.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for q,(p,c) in zip(e,stops):q.position=p;q.color=(*c,1) if len(c)==3 else c
        return x.outputs[0]
    def bsdf(s,col,rough=.5,metal=0.,spec=.5,**kw):
        x=s.n('BsdfPrincipled');s.sv(x.inputs['Base Color'],col);s.sv(x.inputs['Roughness'],rough);s.sv(x.inputs['Metallic'],metal);s.sv(x.inputs['Specular IOR Level'],spec)
        for a,b in kw.items():s.sv(x.inputs[a.replace('_',' ')],b)
        return x
    def bump(s,h,strength=.3,dist=.02,normal=None):
        x=s.n('Bump');s.sv(x.inputs['Height'],h);x.inputs['Strength'].default_value=strength;x.inputs['Distance'].default_value=dist
        if normal:s.l(normal,x.inputs['Normal'])
        return x.outputs[0]
    def mixs(s,f,a,b):
        x=s.n('MixShader');s.sv(x.inputs[0],f);s.l(a,x.inputs[1]);s.l(b,x.inputs[2]);return x.outputs[0]
    def done(s,sh):s.l(sh.outputs[0] if hasattr(sh,'outputs') else sh,s.out.inputs[0]);return s.m
def glass(t,interior,r0,tint,normal=None,rough=.015):
    """a window pane by day: fresnel mirror over a dim room"""
    d=t.n('BsdfDiffuse');t.sv(d.inputs[0],interior);g=t.n('BsdfAnisotropic') if False else t.n('BsdfGlossy');t.sv(g.inputs[0],tint);g.inputs['Roughness'].default_value=rough
    if normal:t.l(normal,g.inputs['Normal'])
    lw=t.n('LayerWeight');lw.inputs[0].default_value=.5
    if normal:t.l(normal,lw.inputs['Normal'])
    f5=t.math('POWER',lw.outputs['Facing'],3.4);f=t.math('ADD',r0,t.math('MULTIPLY',f5,1-r0),clamp=True);return t.mixs(f,d.outputs[0],g.outputs[0])
