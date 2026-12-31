"""python hand_look.py out.png t : the right and the left hand with the stick in clay, near, from three sides"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, numpy as np
from mathutils import Vector
from PIL import Image
import common, mh, men, body, d_pose, grip, swing
common.TMP=''; out,t=sys.argv[1],float(sys.argv[2]); common.reset(); import strong; strong.on(); v=mh.shape(**men.MEN['drummer']['shape']); bo,L=body.make(v,common.plain('clay',(.45,.3,.22))); arm,W=body.armature(v); body.bind(bo,arm,W); common.testlight(); P,G=grip.take(arm,swing.stance(t)); m2=common.plain('st',(.10,.05,.03)); I=[]
for S in 'RL':
    g,s,_=G[S]; common.stick(g-s*.062,g+s*d_pose.LEN,.0165,m2); g=np.array(g); sg=-1 if S=='R' else 1
    import scene1
    cam=np.array(scene1.camera(t)[0]); u=(cam-g)/np.linalg.norm(cam-g)
    for i,at in enumerate((u*.62,np.array([sg*.35,-.35,-.38]),np.array([-sg*.42,-.35,.25]))):
        p=out+'.%s%d.png'%(S,i); common.shot(p,tuple(g+at),tuple(g),85,(420,420),spp=12); I.append(p)
A=Image.new('RGB',(1260,840)); [A.paste(Image.open(p).convert('RGB'),(i%3*420,i//3*420)) for i,p in enumerate(I)]; A.save(out); [os.remove(p) for p in I]
