"""Stage 1: body, pose, cloth simulation.  python stage1.py [man]   -> <tmp>/<man>_1.blend"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, time, json, numpy as np
import mh, skin, body, men, pose, common, cloth
who=(sys.argv[1:] or ['gunner'])[0]; C=men.MEN[who]; t0=time.time(); common.reset(); sc=bpy.context.scene
v=mh.shape(**C['shape']); clay=common.plain('clay',(.45,.3,.22)); b,L=body.make(v,clay); arm,W=body.armature(v); body.bind(b,arm,W)
F0,F1,F2=1,C.get('frames',(26,60))[0],C.get('frames',(26,60))[1]; sc.frame_start=F0; sc.frame_end=F2
[setattr(p,'rotation_mode','QUATERNION') for p in arm.pose.bones]; P,G=__import__(C['stance']).take(arm,L,C.get('pose',{})) if C.get('stance') else (lambda P:(P,pose.hold(P,arm,L)))(pose.aim(arm,C.get('pose',{}))); pose.key(arm,F1)
# the cloth is cut in the standing position but starts already hung on the posed arms; only the legs step out, slowly
from mathutils import Quaternion
for p in arm.pose.bones:
    if p.name.startswith(('upperleg','lowerleg','foot','toe')): p.rotation_quaternion=Quaternion()
pose.key(arm,F0)
top,zw=cloth.coat_top(v,arm,W,C.get('coat',{})); sk=cloth.skirt(v,arm,zw,C.get('skirt',{})); tr=cloth.trousers(v,arm,W,C.get('trousers',{}))
sc.frame_set(1)
co=b.modifiers.new('hit','COLLISION'); b.collision.thickness_outer=.004; b.collision.cloth_friction=6
lc=cloth.legs(v,arm,W,.034); lc.modifiers.new('hit','COLLISION'); lc.collision.thickness_outer=.003
cb=bpy.data.collections.new('hit_body'); cb.objects.link(b); cl=bpy.data.collections.new('hit_legs'); cl.objects.link(lc); lc.hide_render=True
s=cloth.cloth_mod; mods=[(top,s(top,rest='rest',**C.get('stuff',{}))),(tr,s(tr,rest='rest',**C.get('stuff',{}))),(sk,s(sk,air=2.0,**C.get('stuff',{})))]
for o,m in mods: m.point_cache.frame_start=F0; m.point_cache.frame_end=F2
for o,m in mods: m.collision_settings.collection=cl if o is sk else cb
print('verts',[len(o.data.vertices) for o,_ in mods],flush=True)
for f in range(F0,F2+1):
    sc.frame_set(f)
    if f%10==0: print('frame',f,round(time.time()-t0),'s',flush=True)
dg=bpy.context.evaluated_depsgraph_get(); out=[]
for o in (b,top,sk,tr):
    m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=common.link(bpy.data.objects.new('fin_'+o.name,m))
    if o is not b:
        r=np.zeros(len(o.data.vertices)*3,'f'); (o.data.shape_keys.key_blocks['rest'].data if o.data.shape_keys else o.data.vertices).foreach_get('co',r); m.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',r)
head=arm.pose.bones['head']; M=head.matrix@head.bone.matrix_local.inverted()
sc['info']=json.dumps(dict(G=G,zw=zw,who=who,head=[list(r) for r in M],L={k:(x.tolist() if hasattr(x,'tolist') else float(x)) for k,x in L.items()}))
bones={p.name:[list(p.head),list(p.tail)] for p in arm.pose.bones}; sc['bones']=json.dumps(bones)
for o in (b,top,sk,tr,arm,lc): o.hide_render=True; o.hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=common.TMP+who+'_1.blend',compress=False); print('done',round(time.time()-t0))
