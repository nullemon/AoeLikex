"""Soot on hit stone walls: half as dark, and gone before the edge of the piece, so that no hard line stands beside the next one.  python3 -I soot.py <assets/sprites> <folder with the hit walls as rendered> <out folder>"""
import json,sys,numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter
S,F,O=sys.argv[1:4];m=json.load(open(S+'/manifest.json'))
for a in ('wall_a2','wall_a3','wall_a4','wall_a5'):
    b,h=m['buildings'][a],m['hurts'][a];I=np.asarray(Image.open(S+'/'+b['file']).convert('RGBA')).astype(float);src=Image.open(F+'/'+h['file']);H=np.asarray(src.convert('RGBA')).astype(float);N=H.copy();fr=b.get('frames') or [[0,0,b['w'],b['h'],b['ax'],b['ay']]];tot=0
    if len(fr)*h['per']!=len(h['frames']):print(a,'frames do not fit');continue
    for k,(x,y,w,hh,ax,ay) in enumerate(h['frames']):
        X,Y,W,V,AX,AY=fr[k//h['per']];Q=H[y:y+hh,x:x+w];B=np.zeros_like(Q);dx,dy=ax-AX,ay-AY
        for (s0,s1,t0) in [(max(0,dy),min(hh,V+dy),max(0,-dy))]:
            u0,u1,v0=max(0,dx),min(w,W+dx),max(0,-dx);B[s0:s1,u0:u1]=I[Y+t0:Y+t0+s1-s0,X+v0:X+v0+u1-u0]
        both=(Q[...,3]>200)&(B[...,3]>200);r=np.where(both[...,None],Q[...,:3]/np.maximum(B[...,:3],12),1);L=r.mean(-1);w_=uniform_filter(both.astype(float),5)+1e-6;mean=uniform_filter(np.where(both,L,0),5)/w_;var=uniform_filter(np.where(both,L*L,0),5)/w_-mean**2
        lum=lambda T:np.where(both,T[...,:3].mean(-1),0)
        def flat(T):
            a=lum(T);m1=uniform_filter(a,7)/w7;return np.where(both,a-m1,0),np.sqrt(np.maximum(uniform_filter(a*a,7)/w7-m1**2,0)),m1
        w7=uniform_filter(both.astype(float),7)+1e-6;(da,sa,ma),(db,sb,mb)=flat(Q),flat(B)
        cor=uniform_filter(da*db,7)/w7/(sa*sb+1e-6);same=np.where(sb/np.maximum(mb,1)>.07,cor>.8,sa/np.maximum(ma,1)<.12) # the same stones under it: soot. Other stones: a hole, leave it
        soot=both&same&(L<.93)&(np.sqrt(np.maximum(var,0))<.13)&(L>mean-.14);soot=uniform_filter(soot.astype(float),3)*both
        xx=np.abs(np.arange(w)-ax);seam=np.minimum(np.clip((xx-5)/20,0,1),np.clip((58-xx)/20,0,1))[None,:]; keep=.5*seam # seams: the middle of the piece, where the next one covers it, and both ends
        near=uniform_filter((both&(L>.42)&(mean>.5)).astype(float),3)*both*(1-seam);mix=np.maximum(soot*(1-keep),near)[...,None]
        P=N[y:y+hh,x:x+w];P[...,:3]=Q[...,:3]*(1-mix)+B[...,:3]*mix;tot+=(soot>.5).sum()
    print(a,'soot points',tot,'of',(H[...,3]>200).sum());Image.fromarray(N.round().clip(0,255).astype(np.uint8)).save(O+'/'+h['file'],optimize=True)
