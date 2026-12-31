import numpy as np
from PIL import Image
m=Image.open('let/maker.png').convert('RGBA'); a=np.asarray(m)[...,3].max(0)>40; g=[];s=None
for i,v in enumerate(a):
    if not v and s is None: s=i
    if v and s is not None: g.append((i-s,s,i)); s=None
g=sorted([q for q in g if q[1]>0])[-2:]; c=max(g,key=lambda q:q[1]); print(g)
L=m.crop((0,0,c[1]+4,m.height)); R=m.crop((c[2]-4,0,m.width,m.height)); W=max(L.width,R.width)
o=Image.new('RGBA',(W,m.height*2+22)); o.alpha_composite(L,((W-L.width)//2,0)); o.alpha_composite(R,((W-R.width)//2,m.height+22)); o.save('name.png'); print(o.size)
