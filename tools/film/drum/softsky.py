"""lays the new sky with the soft torn mist behind the finished pictures of 2b: what differs from the old sky stands in front.  softsky.py outdir [pictures]"""
import sys,os,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, minimum_filter as MN
out=sys.argv[1]; os.makedirs(out,exist_ok=True); L=[int(x) for x in sys.argv[2:]] or list(range(156,192))
o,n=np.load('workm/old.npy')[:,:,:3].astype(float),np.load('workm/new.npy')[:,:,:3].astype(float); sm=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
y=np.arange(1080)[:,None]; x=np.arange(1920)[None]; rng=np.random.default_rng(3); w=G(rng.normal(size=(1080,1920)),(16,150)); w/=w.std(); base=np.array([85.,83,97]); s=sm((415+22*w-y)/230.)[...,None]      # from the land upwards the mist gives way slowly and unevenly
n=G(n,(5,8,0)); haze=np.where((y<440)[...,None],base,o); new=haze+(n-haze)*s; new=np.where((y>=440)[...,None],o,new); d=new-o
k=(new+4)/(o+4); rb=o[...,0]-o[...,2]
from scipy.ndimage import binary_closing as BC, binary_fill_holes as FH, binary_opening as BO, label
HZ=np.array([85.,83,97]); box=lambda x0,x1,y0,y1,e: sm((x-x0)/e)*sm((x1-x)/e)*sm((y-y0)/e)*sm((y1-y)/e)
TREE=np.maximum(box(70,470,110,520,40),box(1112,1330,230,520,16))
for i in L:
    a=np.asarray(Image.open('scene2b3/%d.png'%(1000+i)).convert('RGB'),float); b=G(a,(1.,1.,0))
    f=(b[...,0]-b[...,2]>rb+13)|(b.max(-1)<47)|((b[...,0]-b[...,2]>28)&(b[...,0]<o[...,0]-38)); f=BO(f,iterations=2); m,_=label(f); z=np.bincount(m.ravel()); z[0]=0; f=(z>6000)[m]      # horse and rider: warm or black, and large; what is far off is blue and takes the light of the sky behind it
    f=FH(BC(np.pad(f,20,mode='edge'),iterations=9))[20:-20,20:-20]; w=1-G(f.astype(float),1.2)
    u=o-HZ; c=np.clip(((a-HZ)*u).sum(-1)/np.maximum((u*u).sum(-1),150),0,1)[...,None]; tr=np.minimum(a+c*(new-o),np.maximum(new,HZ)); t=TREE[...,None]; q=a*k*(1-t)+tr*t      # the far trees have wholly the colour of the mist: they melt into it
    r=a*(1-w[...,None])+q*w[...,None]; Image.fromarray(np.clip(r+np.random.default_rng(i).random(r.shape),0,255).astype('uint8')).save(out+'/%d.png'%(1000+i))
    if len(L)<4: Image.fromarray((w*255).astype('uint8')).save(out+'/w%d.png'%i)
