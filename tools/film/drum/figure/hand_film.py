"""python hand_film.py out.jpg picture... : both hands about 4 times as large as in the film, seen from the film's own side (above: his right, below: his left), clay.   GRIP=file.npz"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, numpy as np
from PIL import Image, ImageDraw
import common, mh, men, body, d_pose, grip, swing, strong, scene1
common.TMP=''; common.reset(); strong.on(); scene1.day.flanks(); v=mh.shape(**men.MEN['drummer']['shape']); bo,L=body.make(v,common.plain('clay',(.45,.3,.22))); arm,W=body.armature(v); body.bind(bo,arm,W); common.testlight(); m2=common.plain('st',(.10,.05,.03)); out=sys.argv[1]; T=[float(x) for x in sys.argv[2:]]; A=Image.new('RGB',(480*len(T),960))
for i,n in enumerate(T):
    P,G=grip.take(arm,swing.stance(n/24)); K=[]
    for S in 'RL': g,s,_=G[S]; K.append(common.stick(g-s*.062,g+s*d_pose.LEN,float(os.environ.get('WR',.0165)),m2))
    for j,S in enumerate('RL'):
        g=np.array(G[S][0]); cam=np.array(scene1.camera(min(n/24,3.3))[0]); u=(cam-g)/np.linalg.norm(cam-g); p=out+'.%s%d.png'%(S,i); common.shot(p,tuple(g+u*.75),tuple(g),62,(480,480),spp=14); A.paste(Image.open(p).convert('RGB'),(i*480,j*480)); os.remove(p); ImageDraw.Draw(A).text((i*480+6,j*480+6),'%s %g'%(S,n),fill='white')
    for o in K: bpy.data.objects.remove(o)
A.save(out,quality=93)
