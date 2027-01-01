"""scene 3: the strap showed through the turban tail (1256..1290): the slit is closed with the cloth left and right of it, row by row.  slit.py infolder outfolder first last"""
import sys,os,numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation as D,binary_opening,label,gaussian_filter as G,gaussian_filter1d as G1
src,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
for n in range(int(sys.argv[3]),int(sys.argv[4])+1):
    a=np.asarray(Image.open('%s/%d.png'%(src,1000+n)).convert('RGB'),float); X0,Y0=1240,560; c=a[Y0:1080,X0:1640].copy(); H,W=c.shape[:2]
    yel=(c[...,0]-c[...,2]>62)&(c[...,0]>75); l,k=label(yel); z=np.bincount(l.ravel()); z[0]=0; T=l==z.argmax()
    m=np.zeros((H,W),bool)
    for y in range(H):
        x=np.where(T[y])[0]
        if len(x)>25:
            r=c[y,x[0]:x[-1]+1,0]; s=x[0]; L=len(r)
            base=np.array([min(r[max(0,i-16):max(1,i-5)].max() if i>6 else 0,r[i+6:i+17].max() if i<L-7 else 0) for i in range(L)])
            d=(~T[y,s:s+L])|(r<base*.66); d[:5]=0; d[-5:]=0; m[y,s:s+L]=d&(np.arange(L)<L*.6)
    N=[1260,1262,1265,1268,1271,1274,1277,1280,1282,1284]; f_=lambda v: int(round(np.interp(1000+n,N,v))); y0,y1=f_([728,742,758,790,823,858,890,917,936,956])-4,f_([745,764,823,853,886,913,934,948,956,968]); x0,x1=1432,1462; B_=np.zeros_like(m); B_[y0-Y0:y1-Y0,x0-X0:x1-X0]=1; m&=B_&(1260<=1000+n<=1284)
    l,k=label(m,np.ones((3,3))); z=np.bincount(l.ravel()); z[0]=0; keep=np.where(z>=6)[0]; keep=[q for q in keep if np.where(l==q)[0].ptp()>=4] if hasattr(np.ndarray,'ptp') else [q for q in keep if np.ptp(np.where(l==q)[0])>=4]
    m=np.isin(l,keep); tot=int(m.sum())
    if tot:
        M=D(m,np.ones((3,5)),iterations=1); M=D(M,np.ones((3,1)),iterations=2); f=c.copy(); hp=c-G(c,(2,2,0))
        for y in range(H):
            x=np.where(M[y])[0]
            if not len(x): continue
            for g in np.split(x,np.where(np.diff(x)>1)[0]+1):
                p,q=g[0]-1,g[-1]+1
                if p<3 or q>W-20: continue
                A,B=c[y,p-2:p+1].mean(0),c[y,q:q+3].mean(0); u=((g-p)/(q-p))[:,None]; f[y,g]=A*(1-u)+B*u+hp[y,np.minimum(g+len(g)+4,W-1)]*.7
        w=np.clip(G(M.astype(float),.8)*1.6,0,1)[...,None]; s_=f.copy(); s_=np.where(M[...,None],.5*f+.5*np.stack([G1(f[...,j],1.2,axis=0) for j in range(3)],-1),f); c=c*(1-w)+s_*w
    b=a.copy(); b[Y0:1080,X0:1640]=c; Image.fromarray(np.clip(b+.5*(tot>0),0,255).astype('uint8')).save('%s/%d.png'%(out,1000+n)); print(n,tot,(np.argwhere(m).min(0)+[Y0,X0]).tolist() if tot else '')
