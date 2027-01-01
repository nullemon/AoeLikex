import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np
import mh, skin, body, men, pose, common, gun
from mathutils import Vector
common.reset(); C=men.MEN['gunner']; v=mh.shape(**C['shape'])
m=common.plain('clay',(.45,.3,.22)); b,L=body.make(v,m); arm,W=body.armature(v); body.bind(b,arm,W)
P=pose.aim(arm,C.get('pose',{})); G=pose.hold(P,arm,L)
print(G, 'eyes',[tuple(round(x,3) for x in pose.follow(arm,'head',L[k])) for k in ('leye','reye')], 'height',v[:13380,2].max()-v[:13380,2].min(), v[:13380,2].min())
E=gun.build(); E.location=(G['x'],G['yb'],G['z']); common.testlight(); q=sys.argv[1:] or ['r','f','l','t']
for k in q: common.shot(f'p_{k}.png',*{'r':((-3.2,-.9,1.35),(0,-.2,.95),50,(520,760)),'f':((-1.0,-3.4,1.5),(0,-.1,.95),50,(520,760)),'l':((3.0,-1.6,1.4),(0,-.2,.95),50,(520,760)),'R':((-1.0,-.75,1.25),(-.06,-.27,1.44),60,(620,600)),'L':((.7,-1.3,1.25),(-.04,-.68,1.42),60,(620,600)),'U':((-.75,-1.1,1.40),(-.06,-.68,1.43),70,(620,600)),'t':((-.7,-1.2,1.75),(-.05,-.3,1.40),45,(620,760))}[k],spp=12)
common.sheet([f'p_{k}.png' for k in q],'p.png')
