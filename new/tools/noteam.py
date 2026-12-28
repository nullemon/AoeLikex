"""noteam.py names...: things that belong to nobody: a stray red-violet of the palette would be tinted in a player's colour, so it becomes brick brown of the same brightness. Only palette entries change."""
import sys
from PIL import Image
import numpy as np
for n in sys.argv[1:]:
    p='st/'+n+'.png'; i=Image.open(p); assert i.mode=='P'; before=np.array(i); pal=i.getpalette(); t=i.info.get('transparency'); k=0
    for c in range(len(pal)//3):
        r,g,b=pal[3*c:3*c+3]
        if min(r,b)>g*1.3+6 and abs(r-b)<60 and (before==c).any(): pal[3*c:3*c+3]=[r,round(r*.56),round(r*.38)]; k+=1
    i.putpalette(pal); i.save(p,transparency=t,optimize=False); j=Image.open(p); assert (np.array(j)==before).all() and j.info.get('transparency')==t; print(n,k,'colours')
