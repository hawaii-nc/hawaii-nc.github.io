"""blender -b -P build.py -- <out.blend> [far]"""
import bpy,sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit,land
A=sys.argv[sys.argv.index("--")+1:]
S=bpy.context.scene;c=bpy.data.objects.new("cam",bpy.data.cameras.new("cam"));S.collection.objects.link(c);S.camera=c
kit.world();land.terrain();land.sea();land.ridge_lights();land.skyline()
if "far" not in A:
    import reef;reef.build()
bpy.ops.wm.save_as_mainfile(filepath=A[0],compress=False)
