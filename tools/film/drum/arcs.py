"""pictures 49 and 96: takes out the thin bright arcs of the stick heads and draws the rows of dots of the fastest grains out into lines"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1, grey_opening as GO
A={49:[[(903,232),(907,248),(920,297),(936,359),(947,412),(959,479)],[(1139,300),(1144,317),(1152,350),(1159,399),(1163,459)]],96:[[(914,305),(920,326),(931,368),(940,426),(949,488),(956,541),(961,600),(963,640)]]}; TOP={49:(250,420),96:(430,560)}
for n,LL in A.items():
    a=np.asarray(Image.open('film/ten2/%04d.png'%n).convert('RGB'),float); r=a.copy(); H,W=a.shape[:2]; X=np.arange(W)
    for L in LL:
        L=np.array(L,float); y0,y1=int(L[0,1]),int(L[-1,1])
        for y in range(y0,y1):
            x=np.interp(y,L[:,1],L[:,0]); e=min(1,(y-y0)/18,(y1-y)/40); h=13; m=np.where(abs(X-x)<30)[0]; l=a[max(y-1,0):y+2,int(x)-h-6:int(x)-h].mean((0,1)); q=a[max(y-1,0):y+2,int(x)+h:int(x)+h+6].mean((0,1)); u=np.clip((m-(x-h))/(2*h),0,1)[:,None]; bg=l*(1-u)+q*u; w=np.exp(-(np.abs(m-x)/10.)**4)[:,None]*e*.92
            r[y,m]=r[y,m]*(1-w)+np.minimum(r[y,m],bg+3)*w
    b=np.stack([GO(G(r[...,c],.7),size=(17,17)) for c in range(3)],-1); b=G(b,(3,3,0)); d=np.clip(r-b,0,None); big=G((b.max(-1)>150).astype(float),8)[...,None]      # big: the lamps stay
    line=G1(d,13,axis=0)*1.15; y=np.arange(H)[:,None,None]; t0,t1=TOP[n]; w=np.clip((t1-y)/(t1-t0),0,1)*(1-np.clip(big*3,0,1)); w=w*np.clip((X[None,:,None]-690)/60,0,1); r=r*(1-w)+(r-d+line)*w
    Image.fromarray(np.clip(r+np.random.default_rng(n).random(r.shape),0,255).astype('uint8')).save('workm/arc%d.png'%n)
s=Image.new('RGB',(1800,700))
for k,n in enumerate((49,96)): s.paste(Image.open('workm/arc%d.png'%n).crop((560,80,1460,780)),(k*900,0))
s.save('workm/arcs.png')
