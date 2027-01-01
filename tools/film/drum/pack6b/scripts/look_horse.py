import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,common,numpy as np
from horse import hp
bpy.ops.wm.open_mainfile(filepath=common.TMP+'horse.blend',use_scripts=False); common.testlight()
for o in bpy.data.objects:
    if o.name.startswith(('noseband','browband','headstall','cheek','throat','bitstrap')) and 'st' not in o.name[6:]: V=np.array([v.co[:] for v in o.data.vertices]); print(o.name,len(V),V.min(0).round(3),V.max(0).round(3))
n=[]
for k,l,a,ln in (('f',(.55,-1.9,-.05),(0,-.15,-.20),62),('s',(1.7,-.75,-.1),(0,-.10,-.22),62)):
    common.shot('k_%s.png'%k,l,a,ln,(620,640),spp=14); n.append('k_%s.png'%k)
common.sheet(n,'k.png')
