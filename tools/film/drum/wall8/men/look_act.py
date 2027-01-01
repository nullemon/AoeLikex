"""look_act.py man  -> a sheet of clay pictures of the movement"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np, mh, body, men, act, common, watch
from mathutils import Matrix
who=sys.argv[1]; fr=[int(x) for x in sys.argv[2].split(',')]; cam=sys.argv[3] if len(sys.argv)>3 else 'f'; common.reset(); C=watch.MEN[who]; v=mh.shape(**C['shape']); m=common.plain('clay',(.45,.3,.22)); b,L=body.make(v,m); arm,W=body.armature(v); body.bind(b,arm,W); A=C['act']; r,out=act.act(arm,A,L); act.keys(arm,r,out,A,18)
sh=common.plain('s',(.1,.03,.02)); bpy.ops.mesh.primitive_cylinder_add(radius=.29,depth=.02); D=bpy.context.object; D.data.materials.append(sh); bpy.ops.mesh.primitive_cylinder_add(radius=.014,depth=2.5,location=(0,0,.15)); S=bpy.context.object; bpy.ops.object.transform_apply(location=True); S.data.materials.append(sh); bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(common.plain('g',(.35,.3,.25))); common.testlight(); N=[]
for f in fr:
    bpy.context.scene.frame_set(f+50); D.matrix_world=Matrix(out[f][2].tolist()); S.matrix_world=Matrix(out[f][1].tolist()); c=np.array(arm.matrix_world@arm.pose.bones['root'].head); d=dict(f=(-1.6,-4.2,.5),s=(4.4,-1.,.4),b=(-1,4.2,.6),n=(-4.4,-.5,.4))[cam]; common.shot(f'a_{f}.png',tuple(c+d),(c[0],c[1],1.05),50,(300,420),spp=8); N.append(f'a_{f}.png')
common.sheet(N,f'act_{who}_{cam}.png')
