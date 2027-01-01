"""scene 3: the rising sun melts into the mist below instead of ending in a cut line.  sun.py outdir pictures..."""
import sys,os,numpy as np
from PIL import Image
from scipy.ndimage import label, gaussian_filter as G
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
def sun(a):
    m=a[:620,:900].min(-1)>247; l,n=label(m)
    if not n: return None
    z=np.bincount(l.ravel()); z[0]=0; k=z.argmax(); y,x=np.where(l==k); return None if z[k]<30 else (x.min(),x.max(),y.min(),y.max(),z[k])
if __name__=='__main__':
    for n in map(int,sys.argv[2:]):
        src='scene3tail' if n<252 else 'scene3film'; im=Image.open('%s/%d.png'%(src,1000+n)).convert('RGB'); a=np.asarray(im,float); q=sun(a); print(n,q)
        if q is None or len(sys.argv)<4 and 0: im.save(out+'/%d.png'%(1000+n)); continue
        x0,x1,y0,y1,_=q; r=14.; cx=(x0+x1)/2; h=y1-y0+1; x=slice(int(x0)-12,int(x1)+13); Y,X=np.mgrid[y0-6:y1+7,x]; p=a[y0-6:y1+7,x].copy()
        R=p[:,[0,1,-2,-1]].mean(1)[:,None]; w=np.clip((y1+1.5-Y)/(h*.62),0,1); w=w*w*(3-2*w); d=p-R; a2=a.copy(); a2[y0-6:y1+7,x]=R+d*w[...,None] if 1 else p; k=min(1,max(0,(n-253)/40)); k=k*k*(3-2*k); a2=a*(1-k)+a2*k; a2=np.clip(a2+np.random.default_rng(n).random(a.shape),0,255); Image.fromarray(a2.astype('uint8')).save(out+'/%d.png'%(1000+n))
