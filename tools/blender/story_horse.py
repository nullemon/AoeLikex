"""The horse of the film (opening_horse.py), posed and seen exactly from the side: its outlines and its light, as a guide for the brush.
Used by horse() in storykit.py, in the points of that drawing: x = 480 + 381 X, y = 960 - 381 Z.
    python3 tools/blender/story_horse.py        writes tools/blender/story_horse.npz        (a few minutes, no Blender window)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, scipy.ndimage as nd

from opening_horse import *
S=shape(.012,None); sk=Body(S); F=S['faces']; I=np.eye(4); GAIT=.255; W=S['W']
def stand(f=(0,0,0,0),h=(0,0,0,0),f2=(0,0,0,0),h2=(0,0,0,0)):
    B={j:I.copy() for j in J}
    for s,a,b in (('R',f,h),('L',f2,h2)):
        B['arm'+s]=about(BT,rot('y',a[0])); B['fore'+s]=B['arm'+s]@about(EL,rot('y',a[1])); B['cannon'+s]=B['fore'+s]@about(KN,rot('y',a[2])); B['hoof'+s]=B['past'+s]=B['cannon'+s]@about(FE,rot('y',a[3]))
        B['thigh'+s]=B['hamt'+s]=about(HI,rot('y',b[0])); B['gaskin'+s]=B['hamb'+s]=B['thigh'+s]@about(ST,rot('y',b[1])); B['shank'+s]=B['gaskin'+s]@about(HK,rot('y',b[2])); B['foot'+s]=B['pasth'+s]=B['shank'+s]@about(FT,rot('y',b[3]))
    return B
c=Canter(); 
P={'stand':stand(f=(3,-1,0,-2),h=(6,-3,3,-6),h2=(-8,3,0,5),f2=(-4,-2,0,6)),'walk':stand(f=(-9,-46,92,34),h=(9,-4,5,-10),h2=(-9,4,-2,7),f2=(3,0,0,-3)),'gallop':c.pose(GAIT)}
off=c.v*(GAIT)
nk=W[:,[J.index(q) for q in('neck1','neck2','head')]].sum(1); own=lambda *q:W[:,[J.index(n) for n in q]].sum(1)
left=own(*[a+'L' for a in('fore','cannon','hoof','past','gaskin','shank','foot','pasth','hamb')])+.0*nk; leftall=own(*[j for j in J if j.endswith('L')])
hoof=lambda V0:V0[:,2]<.085
N,U=1100,2; L3=np.array([-.45,-.62,.64]); L3/=np.linalg.norm(L3); out={}
T=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]])
def raster(V,sel):
    """depth, normal and label images by splatting the triangles, twice as fine"""
    n=N*U; z=np.full((n,n),1e9,np.float32); im=np.zeros((n,n),np.float32); lab=np.zeros((n,n),np.int8); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); vn=np.stack([sum(np.bincount(T[:,j],fn[:,k],len(V)) for j in range(3)) for k in range(3)],1); vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12; vn=vn if (vn*(V-V.mean(0))).sum()>0 else -vn; sh=vn@L3
    X=(np.stack([600+381*V[:,0],960-381*V[:,2]],1))*U; lbl=sel; m=24; rng=np.linspace(0,1,12 if U<4 else 22)
    for a in rng:
        for b in rng:
            if a+b>1.001: continue
            w=(1-a-b,a,b); q=sum(X[T[:,i]]*w[i] for i in range(3)); d=sum(V[T[:,i],1]*w[i] for i in range(3)); s=sum(sh[T[:,i]]*w[i] for i in range(3)); x,y=np.round(q).astype(int).T; ok=(x>=0)&(x<n)&(y>=0)&(y<n)&(lbl[T].min(1)>0); x,y,d,s,l=x[ok],y[ok],d[ok],s[ok],lbl[T[:,0]][ok]; o=np.argsort(-d); x,y,d,s,l=x[o],y[o],d[o],s[o],l[o]; new=np.full((n,n),1e9,np.float32); new[y,x]=d; si=np.zeros((n,n),np.float32); si[y,x]=s; li=np.zeros((n,n),np.int8); li[y,x]=l; k=new<z; z[k]=new[k]; im[k]=si[k]; lab[k]=li[k]
    return z<1e8,im,lab
def outline(m):
    """The largest piece of a mask as a smooth line, clockwise, in the points of the drawing."""
    l,n=nd.label(m); m=np.pad(l==1+np.argmax(nd.sum(m,l,range(1,n+1))),1); y=np.flatnonzero(m.any(1))[0]; x=np.flatnonzero(m[y])[0]; D=[(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)]; p=(y,x); d=6; out=[]
    while len(out)<60000:
        out.append(p)
        for k in range(8):
            q=D[(d+k)%8]
            if m[p[0]+q[0],p[1]+q[1]]: p=(p[0]+q[0],p[1]+q[1]); d=(d+k+5)%8; break
        if p==(y,x) and len(out)>4: break
    q=np.array(out,float)[:,::-1]-1; q=nd.gaussian_filter1d(q,5.,axis=0,mode='wrap'); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.arange(0,L[-1],6.); return np.stack([np.interp(t,L,q[:,i]) for i in(0,1)],1)/U-(120,0)
def head():
    """The light on the head, bent to the chest as in a proud walk; it is laid where storykit draws the head (poll at 790, 178)."""
    global N,U,T
    hd=W[:,J.index('head')]; old=N,U,T; N,U,T=N,4,T[(hd[T]>.12).all(1)]; M=about(PO,rot('y',5)); V=S['V']@M[:3,:3].T+M[:3,3]; V=V*381/(381)-(71/381,0,-79/381); m,im,_=raster(V,(hd>.12).astype(int)); im=nd.median_filter(im,5); g=nd.gaussian_filter(im*m,3)/(nd.gaussian_filter(m.astype(float),3)+.02); a,b=np.percentile(g[m],(3,97)); N,U,T=old; return (np.where(m,np.clip((g-a)/(b-a),0,1)*.86+.14,1)[::4,::4]*255).astype(np.uint8)
keep={'head_light':head()}
for k,B in P.items():
    V=sk([B[j] for j in J]).astype(float)
    if k=='gallop': V[:,0]-=off; V[:,2]-=V[:,2].min()
    V0=S['V']; h=hoof(V0); fore=V0[:,0]>0; lb=np.where(nk>.5,0,1); far=leftall>.55; lb=np.where(far,np.where(fore,4,6),lb); lb=np.where(h&~far,np.where(fore,2,3),lb); lb=np.where(h&far,np.where(fore,5,7),lb)
    for name,vals in (('near',(1,)),('farfore',(4,)),('farhind',(6,)),('hoof_nf',(2,)),('hoof_nh',(3,)),('hoof_ff',(5,)),('hoof_fh',(7,))):
        m,im,_=raster(V,np.isin(lb,vals).astype(int)); m2=nd.binary_fill_holes(nd.binary_closing(m,iterations=4)); keep[f'{k}_{name}']=outline(m2).astype(np.float32); print(k,name,len(keep[f'{k}_{name}']),flush=True)
        if 'hoof' not in name: im=nd.median_filter(im,5); g=nd.gaussian_filter((im*m).astype(float),5)/(nd.gaussian_filter(m.astype(float),5)+.02); keep[f'{k}_{name}_light']=(np.clip(np.where(m2,g,0)*.5+.5,0,1)[::U,::U]*255).astype(np.uint8)
np.savez_compressed(os.path.join(HERE,'story_horse.npz'),**keep)
