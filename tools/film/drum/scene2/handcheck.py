import sys; sys.path.insert(0,'.')
import bpy,numpy as np,common,horse,stand,men,mh,body
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=common.TMP+'horse.blend'); hb=bpy.data.objects['horse']; t=BVHTree.FromPolygons([tuple(stand.world(v.co)) for v in hb.data.vertices],[p.vertices[:] for p in hb.data.polygons])
common.reset(); C=men.MEN['rider']; v=mh.shape(**C['shape']); m=common.plain('clay',(.45,.3,.22)); b,L=body.make(v,m); arm,W=body.armature(v); body.bind(b,arm,W); import pose
def sd(p):
    q,n,_,d=t.find_nearest(Vector(p)); return 1000*(d if (Vector(p)-q).dot(n)>=0 else -d)

def measure():
    for p in arm.pose.bones: p.rotation_mode='QUATERNION'; p.rotation_quaternion=(1,0,0,0); p.location=(0,0,0)
    stand.take(arm,L,C.get('pose',{})); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=b.evaluated_get(dg).to_mesh(); P=np.array([b.matrix_world@q.co for q in me.vertices]); r={}
    for f in range(1,6):
        B=arm.pose.bones[f'finger{f}-3.R']; r[f]=[]
        for q in (np.array(B.tail),np.array(B.head)): k=np.where(np.linalg.norm(P-q,axis=1)<.012)[0]; r[f].append(round(min(sd(P[i]) for i in k),1))
    kn=np.array(arm.pose.bones['finger3-1.R'].head); k=np.where(np.linalg.norm(P-kn,axis=1)<.05)[0]; return r,round(min(sd(P[i]) for i in k),1)
for y in (.062,.064):
    stand.HAND.update(y=y,su=.19,sf=.27,c={},th=0)
    for it in range(7):
        r,pm=measure()
        if it in (0,6): print('y',y,'tip and last joint mm',r,'palm',pm,'bends',{k:round(v,1) for k,v in stand.HAND['c'].items()},'thumb',round(stand.HAND['th'],1),flush=True)
        for f in (2,3,4,5): stand.HAND['c'][f]=float(np.clip(stand.HAND['c'].get(f,0)+(min(r[f])-2.5)*.55,-22,25))
        stand.HAND['th']=float(np.clip(stand.HAND['th']+(min(r[1])-2.5)*.6,-30,20))
