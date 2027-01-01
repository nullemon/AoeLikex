"""2a graded: it starts in the blue night of scene 1 with the warmth of the torch on the face and grows lighter till the blue hour of 2b.  grade2a.py outdir [pictures]"""
import sys,os,numpy as np
from PIL import Image
out=sys.argv[1]; os.makedirs(out,exist_ok=True); L=[int(x) for x in sys.argv[2:]] or list(range(120,156))
lum=lambda a:(a@[.2126,.7152,.0722])[...,None]; sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
for i in L:
    a=np.asarray(Image.open('scene2a/%d.png'%(1000+i)).convert('RGB'),float)/255; a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); p=sm(0,1,(i-120)/35)
    Y=lum(a); mx=a.max(-1,keepdims=True); warm=sm(.03,.30,(a[...,:1]-a[...,2:])/(mx+1e-4)); hot=sm(.35,.9,mx)*warm      # skin, cloth and the glowing match keep their warmth
    g=.30+.18*p; cool=np.array([.56,.74,1.16])*(1-p)+np.array([.80,.86,1.08])*p; b=(a*.55+Y*.45)*cool*g; w=a*np.array([1.10,.86,.66])*(g*1.45); q=b*(1-warm)+w*warm; q=q*(1-hot)+a*hot
    q=np.clip(q,0,1); q=np.where(q<=.0031308,q*12.92,1.055*q**(1/2.4)-.055); rng=np.random.default_rng(i); Image.fromarray(np.clip(q*255+rng.random(q.shape)-.5+.5,0,255).astype('uint8')).save(out+'/%d.png'%(1000+i))
