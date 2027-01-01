"""second step of 6b: the lowest strip (scene6bl_strip, PART=.13,.91,0,.12) over scene6bt -> scene6bu; soft edge above and at the sides, none at the bottom"""
import os, shutil, numpy as np
from PIL import Image
W,H=1920,1080; x0=round(.13*W); os.makedirs('scene6bu',exist_ok=True); old=set(open('workm/turban_old.txt').read().split()); r=lambda q:(lambda u:u*u*(3-2*u))(np.clip(q/36,0,1))
for n in range(1624,1696):
    a,o,p=f'scene6bt/{n}.png',f'scene6bu/{n}.png',f'scene6bl_strip/{n}.png'
    if str(n) not in old: shutil.copyfile(a,o); continue
    if not os.path.exists(p): print('no strip',n); continue
    A=np.asarray(Image.open(a).convert('RGB'),float).copy(); q=np.asarray(Image.open(p).convert('RGB'),float); h,w=q.shape[:2]; yt=H-h; e,xl=min((np.abs(A[yt:yt+35,x:x+w]-q[:35]).mean(),x) for x in range(x0-2,x0+3)); B=A[yt:,xl:xl+w]; x=np.arange(w)+.5; y=np.arange(h)+.5; m=np.minimum(np.minimum(r(x-4),r(w-4-x))[None],r(y-4)[:,None])[...,None]
    print(n,(w,h),'at',xl,yt,'upper edge difference',round(float(e),2),'changed most',np.abs((q-B)*m)[-60:].max().round()); A[yt:,xl:xl+w]=B*(1-m)+q*m; Image.fromarray(np.uint8(np.clip(A+.5,0,255))).save(o)
