"""q_head.py views samples [bald]: her bare head for a look"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, common, mh, skin, body, hair, q_hair, numpy as np, os, importlib
from q_who import QUEEN as C
from mathutils import Vector
if os.path.isfile(os.path.join(mh.SKIN,C['skin']['tex'][0])) is False: mh.SKIN=os.path.join(mh.HERE,'..','dl','npm','ara3d-data','package','assets','textures')
os.makedirs(common.TMP+'q',exist_ok=True); q=sys.argv[1]; spp=int(sys.argv[2]); common.reset(); v=mh.shape(**C['shape']); b,L=body.make(v,skin.skin(**C['skin'])); s=b.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=2
a=np.zeros(13380*4,'f'); at=b.data.attributes['mask'].data; at.foreach_get('color',a); a=a.reshape(-1,4); import q_skin; q_skin.mask(v,L,a,C); at.foreach_set('color',a.ravel())
em=skin.eye_material(C['iris'],.6,.05,.66); 
h=L['nose']+np.array([0,.06,.030]); gz=np.array([-.08,-1,.0]); [skin.make_eye(k,L[k+'eye'],L[k+'eyeR'],gz,em) for k in 'lr']; print({k:np.round(x,4).tolist() for k,x in L.items()},v[:13380,2].max())
D=hair.dense(b); I=np.eye(4)
if len(sys.argv)<4: hair.face_hair(D,L,I,C['hair']); q_hair.tied(D,L,I,36000,grey=.03)
common.light('AREA',14,(1,.9,.8),h+[-.8,-1.1,.6],h,.35); common.light('AREA',6,(.8,.88,1),h+[1,-.6,.1],h,1); common.light('AREA',45,(1,.72,.45),h+[.6,.8,.35],h,.4)
sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.17,.19,1)
DR={'f':(0,-1,.0),'q':(-.75,-1,.0),'p':(-1,-.02,0),'l':(.8,-1,0),'e':(.24,-1,-.03)}
for k in q: common.shot(f'q/h_{k}.png',tuple(Vector(h)+Vector(DR[k]).normalized()*.95),tuple(h),85,(640,760),spp)
common.sheet([f'q/h_{k}.png' for k in q],'q/h.png')
