"""python hand_round.py out.jpg [picture] : his right hand with the wood, large, from eight sides.   GRIP=file.npz WR=thickness"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, numpy as np
from PIL import Image
import common, mh, men, body, d_pose, grip, swing, strong
common.TMP=''; common.reset(); strong.on(); v=mh.shape(**men.MEN['drummer']['shape']); bo,L=body.make(v,common.plain('clay',(.45,.3,.22))); arm,W=body.armature(v); body.bind(bo,arm,W); common.testlight(); wr=float(os.environ.get('WR',.0165)); f=float(sys.argv[2]) if len(sys.argv)>2 else 40
P,G=grip.take(arm,swing.stance(f/24)); g,s,_=G['R']; common.stick(g-s*.062,g+s*d_pose.LEN,wr,common.plain('st',(.10,.05,.03))); g,s=np.array(g),np.array(s); a=np.cross(s,[0,0,1.] if abs(s[2])<.9 else [1.,0,0]); a/=np.linalg.norm(a); b=np.cross(s,a); A=Image.new('RGB',(1920,960)); l=bpy.data.lights.new('f','AREA'); l.energy=6; l.size=.6; lo=common.link(bpy.data.objects.new('f',l))
for i in range(8):
    q=i*np.pi/4; u=np.cos(q)*a+np.sin(q)*b+.12*s; lo.location=tuple(g+u*.7+b*.1); lo.rotation_mode='QUATERNION'; from mathutils import Vector; lo.rotation_quaternion=Vector(-u).to_track_quat('-Z','Y'); p=sys.argv[1]+'.%d.png'%i; common.shot(p,tuple(g+u*.62),tuple(g),85,(480,480),spp=12); A.paste(Image.open(p).convert('RGB'),(i%4*480,i//4*480)); os.remove(p)
A.save(sys.argv[1],quality=93)
