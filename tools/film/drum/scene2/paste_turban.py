"""lays the redrawn part (scene6bl_patch, PART=.13,.91,.03,.52) with a soft edge into the old pictures of 6b -> scene6bt; the others are taken whole"""
import os, numpy as np
from PIL import Image
W,H=1920,1080; x0=round(.13*W); y1=H-round(.03*H); os.makedirs('scene6bt',exist_ok=True); old=set(open('workm/turban_old.txt').read().split())
def mask(w,h,f=36):
    r=lambda q:(lambda u:u*u*(3-2*u))(np.clip(q/f,0,1)); x=np.arange(w)+.5; y=np.arange(h)+.5; return np.minimum(np.minimum(r(x-4),r(w-4-x))[None],np.minimum(r(y-4),r(h-4-y))[:,None])[...,None]
for n in range(1624,1696):
    a=f'scene6bl/{n}.png'; o=f'scene6bt/{n}.png'; p=f'scene6bl_patch/{n}.png'
    if os.path.exists(o) or not os.path.exists(a): continue
    if str(n) not in old: Image.open(a).convert('RGB').save(o); continue
    if not os.path.exists(p): continue
    q=np.asarray(Image.open(p).convert('RGB'),float); A=np.asarray(Image.open(a).convert('RGB'),float).copy(); h,w=q.shape[:2]; best=None      # where the part lies, to the pixel
    for yt in range(y1-h-2,y1-h+3):
        for xl in range(x0-2,x0+3):
            e=np.abs(A[yt:yt+40,xl:xl+w]-q[:40]).mean(); best=min(best or (9e9,),(e,yt,xl))
    e,yt,xl=best; B=A[yt:yt+h,xl:xl+w]; m=mask(w,h); ring=(m[...,0]>0)&(m[...,0]<1); print(n,(w,h),'at',xl,yt,'difference in the soft edge',np.abs(q-B)[ring].mean().round(2),(q-B)[ring].mean(0).round(2)); A[yt:yt+h,xl:xl+w]=B*(1-m)+q*m; Image.fromarray(np.uint8(np.clip(A+.5,0,255))).save(o)
