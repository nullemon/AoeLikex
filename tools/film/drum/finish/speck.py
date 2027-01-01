"""scene 3: small red specks of the collar that show through the turban tail are covered with the cloth round them.  speck.py infolder outfolder first last"""
import sys,os,numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation as D,label,gaussian_filter as G
src,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
for n in range(int(sys.argv[3]),int(sys.argv[4])+1):
    a=np.asarray(Image.open('%s/%d.png'%(src,1000+n)).convert('RGB'),float); X0,X1=1330,1500; Y0,Y1=250,1000; c=a[Y0:Y1,X0:X1].copy()
    r,g,b=[c[...,i] for i in range(3)]; yel=(r-b>55)&(r>65)&(g>.44*r); red=(r>50)&(g<.43*r); l,k=label(D(red,iterations=1)); M=np.zeros(red.shape,bool); info=[]
    for q in range(1,k+1):
        m=l==q; z=m.sum()
        if z>260: continue
        ring=D(m,np.ones((3,3)),iterations=9)&~D(m,np.ones((3,3)),iterations=5)
        if yel[ring].mean()<.93: continue
        y,x=np.where(m); h=y.max()-y.min()+1; M|=D(m,np.ones((3,3)),iterations=2)|np.roll(D(m,np.ones((3,3)),iterations=1),max(2,int(h*.45)),0); info.append((int(x.mean())+X0,int(y.mean())+Y0,int(z)))
    if M.any():
        f=c.copy(); hp=c-G(c,(2,2,0)); w0=(~D(M,iterations=1)).astype(float)
        lo=np.stack([G(c[...,i]*w0,(5,2.2)) for i in range(3)],-1)/np.maximum(G(w0,(5,2.2)),1e-6)[...,None]
        ys,xs=np.where(M); f[ys,xs]=lo[ys,xs]+hp[np.clip(ys+16,0,c.shape[0]-1),xs]*.8; w=np.clip(G(M.astype(float),.8)*1.5,0,1)[...,None]; c=c*(1-w)+f*w
    o=a.copy(); o[Y0:Y1,X0:X1]=c; Image.fromarray(np.clip(o+.5*M.any(),0,255).astype('uint8')).save('%s/%d.png'%(out,1000+n)); print(n,info)
