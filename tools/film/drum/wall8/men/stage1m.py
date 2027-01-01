"""Stage 1: body, pose, cloth simulation.  python stage1.py [man]   -> <tmp>/<man>_1.blend"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, time, json, numpy as np
import mh, skin, body, watch as men, pose, common, cloth, act
who=(sys.argv[1:] or ['gunner'])[0]; C=men.MEN[who]; t0=time.time(); common.reset(); sc=bpy.context.scene
v=mh.shape(**C['shape']); clay=common.plain('clay',(.45,.3,.22)); b,L=body.make(v,clay); arm,W=body.armature(v); body.bind(b,arm,W)
K=50; A=C['act']; fit=18; F0=A['f0']-fit-12+K; F2=A['f1']+1+K; BF=A['f0']+K; sc.frame_start=F0; sc.frame_end=F2; A={**A,'f1':A['f1']+1}; r,out=act.act(arm,A,L); act.keys(arm,r,out,A,fit)
G=dict(x=0,z=float(L['leye'][2]),yb=0); sc.frame_set(F0)
top,zw=cloth.coat_top(v,arm,W,C.get('coat',{})); sk=cloth.skirt(v,arm,zw,C.get('skirt',{})); tr=cloth.trousers(v,arm,W,C.get('trousers',{}))
sc.frame_set(F0)
co=b.modifiers.new('hit','COLLISION'); b.collision.thickness_outer=.004; b.collision.cloth_friction=6
lc=cloth.legs(v,arm,W,.034); lc.modifiers.new('hit','COLLISION'); lc.collision.thickness_outer=.003
cb=bpy.data.collections.new('hit_body'); cb.objects.link(b); cl=bpy.data.collections.new('hit_legs'); cl.objects.link(lc); lc.hide_render=True
s=cloth.cloth_mod; mods=[(top,s(top,rest='rest',**C.get('stuff',{}))),(tr,s(tr,rest='rest',**C.get('stuff',{}))),(sk,s(sk,air=.45,mass=.38,quality=9,**C.get('stuff',{})))]
for o,m in mods: m.point_cache.frame_start=F0; m.point_cache.frame_end=F2
for o,m in mods: m.collision_settings.collection=cl if o is sk else cb
print('verts',[len(o.data.vertices) for o,_ in mods],flush=True)
T={k:[] for k in ('body','coat','skirt','trousers','head')}; hb=arm.pose.bones['head']
def grab(o,dg):
    e=o.evaluated_get(dg); m=e.to_mesh(); a=np.zeros(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',a); e.to_mesh_clear(); return a.reshape(-1,3)
for f in range(F0,F2+1):
    sc.frame_set(f)
    if f%10==0: print('frame',f,round(time.time()-t0),'s',flush=True)
    if f<BF: continue
    dg=bpy.context.evaluated_depsgraph_get()
    for o in (b,top,sk,tr): T[o.name].append(grab(o,dg))
    T['head'].append(np.array(hb.matrix@hb.bone.matrix_local.inverted()))
    if f==BF:
        for o in (b,top,sk,tr):
            m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=common.link(bpy.data.objects.new('fin_'+o.name,m)); q.hide_viewport=True
            if o is not b:
                R=np.zeros(len(o.data.vertices)*3,'f'); (o.data.shape_keys.key_blocks['rest'].data if o.data.shape_keys else o.data.vertices).foreach_get('co',R); m.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',R)
        M=hb.matrix@hb.bone.matrix_local.inverted(); bones={p.name:[list(p.head),list(p.tail)] for p in arm.pose.bones}
fr=list(range(A['f0'],A['f1']+1)); n=len(fr); assert len(T['head'])==n,(len(T['head']),n)
foot=lambda b: np.array([Fk[b] for Fk in FK])
FK=[]
for f in fr:
    r.B=[m.copy() for m in out[f][0]]
    for i in range(len(r.names)):
        if r.par[i]<0: r.down(i)
    FK.append({b:r.delta(b) for b in ('foot.L','foot.R','toe3-1.L','toe3-1.R')})
np.savez(common.TMP+who+'.npz',f=fr,spear=np.array([out[f][1] for f in fr]),shield=np.array([out[f][2] for f in fr]),**{k.replace('.','_').replace('-','_'):foot(k) for k in FK[0]},**{k:np.array(v,'f') for k,v in T.items()})
for o in bpy.data.objects:
    if o.name.startswith('fin_'): o.hide_viewport=False
sc['info']=json.dumps(dict(G=G,zw=zw,who=who,head=[list(r) for r in M],L={k:(x.tolist() if hasattr(x,'tolist') else float(x)) for k,x in L.items()}))
sc['bones']=json.dumps(bones)
for o in (b,top,sk,tr,arm,lc): o.hide_render=True; o.hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=common.TMP+who+'_1.blend',compress=False); print('done',round(time.time()-t0))
