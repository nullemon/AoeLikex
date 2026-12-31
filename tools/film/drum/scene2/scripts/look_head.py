"""quick look at one man's head alone:  look_head.py man views samples"""
import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, common, mh, men, skin, body, hair, fabric, numpy as np, json
who=(sys.argv[1:] or ['gunner'])[0]; q=(sys.argv[2:] or ['q'])[0]; spp=int((sys.argv[3:] or [24])[0]); nohair=len(sys.argv)>4
common.reset(); C=men.MEN[who]; v=mh.shape(**C['shape']); b,L=body.make(v,skin.skin(**C['skin'])); s=b.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=2
em=skin.eye_material(); [skin.make_eye(k,L[k+'eye'],L[k+'eyeR'],(0,-1,0),em) for k in 'lr']; print({k:np.round(x,4).tolist() for k,x in L.items()})
D=hair.dense(b); I=np.eye(4)
if not nohair: hair.face_hair(D,L,I,C['hair'])
fabric.turban(D[2],L,I,C.get('turban',{}),fabric.cotton('turban',C['turban_col'],pattern=fabric.border(hi=.16),dust=.12,sheen=.08))
h=L['nose']+np.array([0,.06,.035]); from mathutils import Vector
skin.sweat(D,L,I,150)
common.light('AREA',12,(1,.9,.8),h+[-.8,-.9,.35],h,.6); common.light('AREA',6,(.8,.88,1),h+[1,-.6,.1],h,1); common.light('AREA',45,(1,.72,.45),h+[.6,.8,.35],h,.4)
sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.17,.19,1)
for k in q: common.shot(f'h_{k}.png',tuple(Vector(h)+Vector({'f':(0,-1,.0),'q':(-.75,-1,.0),'p':(-1,-.02,0),'l':(.8,-1,0),'e':(-.45,-1,0)}[k]).normalized()*.95),tuple(h if k!='e' else h+[0,0,.0]),85 if k!='e' else 110,(720,860),spp)
common.sheet([f'h_{k}.png' for k in q],'h.png')
