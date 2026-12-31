"""python swing_clay.py first last folder part n: a quick clay film of the stroke, two views, one part of n"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, json, numpy as np
from mathutils import Vector
import common, mh, men, body, d_pose, grip, swing
a,b,d,k,n=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); os.makedirs(d,exist_ok=True)
common.reset(); v=mh.shape(**men.MEN['drummer']['shape']); m=common.plain('clay',(.45,.3,.22)); m2=common.plain('st',(.2,.09,.04)); bo,L=body.make(v,m); arm,W=body.armature(v); body.bind(bo,arm,W); common.testlight(); wd=common.plain('dr',(.35,.17,.08))
for s in (1,-1): bpy.ops.mesh.primitive_cylinder_add(radius=d_pose.DR['r'],depth=.4,location=Vector((s*d_pose.DR['x'],d_pose.DR['y'],d_pose.DR['z']))-d_pose.DR['n']*.2,vertices=64); o=bpy.context.object; o.rotation_euler=d_pose.DR['n'].to_track_quat('Z','Y').to_euler(); o.data.materials.append(wd)
log=[]
for f in range(a,b+1):
    if f%n!=k: continue
    C=swing.stance(f/24); P,G=grip.take(arm,C); st=[]
    for S in 'LR': g,s,t=G[S]; st+=[common.stick(g-s*.09,g+s*d_pose.LEN,.011,m2)]
    q=lambda x: np.array(P.head(x)); log.append((f,q('lowerarm01.R').round(3).tolist(),q('wrist.R').round(3).tolist(),round(C['miss']['R']*1000,1),round(C['miss']['L']*1000,1)))
    for nm,l,at,ln in (('a',(-1.9,-2.5,1.75),(-.15,-.15,1.40),40),('b',(-3.0,-.25,1.5),(-.2,-.25,1.42),40)): common.TMP=''; common.shot(os.path.join(d,'%s%04d.png'%(nm,f+1000)),l,at,ln,(400,440),spp=6)
    for o in st: bpy.data.objects.remove(o)
    json.dump(log,open(os.path.join(d,'log%d.json'%k),'w'))
