"""python newsky.py <wide sky.exr> <out folder> <pictures> : the finished gate pictures with another sky. Exactly in light: new = old + share of sky x (new sky - old sky).
The share of sky comes from gatecity.py with SKYMASK=1 (the same camera, blur and rays), the way back from colour to light by Newton steps through Blender's own view."""
import sys,os,numpy as np,cv2; import sky2 as Q,view as V,gatejoin as G
S=V.S
def back(y,k,x,n=12):
    """picture colour (0..1) -> light; x = first guess. Only the points handed over."""
    Mi=np.linalg.inv(np.array(Q.WB[k])); f=lambda z: V.fwd(z,k,Q.WB).astype(np.float64); z=np.maximum(x,1e-5).astype(np.float64); best=z.copy(); eb=np.full(len(z),9.)
    for _ in range(n):
        F=f(z.astype(np.float32)); r=F-y; e=np.abs(r).max(1); m=e<eb; best[m]=z[m]; eb=np.minimum(eb,e); 
        if (eb<.0012).mean()>.999: break
        J=np.empty((len(z),3,3)); L=np.log(z)
        for c in range(3): d=L.copy(); d[:,c]+=.02; J[:,:,c]=(f(np.exp(d).astype(np.float32))-F)/.02
        J+=np.eye(3)*1e-4; z=np.exp(np.clip(L-np.clip(np.linalg.solve(J,r[...,None])[...,0],-1.2,1.2),-12,3))
    return best,eb
def change(p,k,A,P,stats=False):
    """p: old picture bgr uint8, A: share of sky 0..1, P: new wide sky"""
    uv=Q.rays(k); so,sn=np.maximum(Q.old(k,uv),0),np.maximum(Q.sky(P,uv),0); m=A>.002; y=p[...,::-1][m].astype(np.float64)/255; a=A[m][:,None]
    clear=a[:,0]>.9; guess=np.where(clear[:,None],so[m],np.maximum(a*so[m]+(1-a)*.05,1e-4)); lin,e=back(y,k,guess); new=np.maximum(lin+a*(sn[m]-so[m]),0); o=V.fwd(new.astype(np.float32),k,Q.WB); o=o+np.where(e[:,None]>.004,0,(y-V.fwd(lin.astype(np.float32),k,Q.WB))*0); out=p[...,::-1].astype(np.float32).copy(); out[m]=o*255
    if stats: print(k,'points',int(m.sum()),'way back worse than 1 of 255:',round(float((e>.004).mean()),4),'darker than the sky allows:',round(float(((lin-a*so[m]).min(1)<-.02).mean()),4))
    return np.clip(out[...,::-1]+.5,0,255).astype(np.uint8)
def mask(k): x=cv2.imread(S+'go/mask/%04d.png'%k,-1); return 1-x[...,3].astype(np.float32)/65535
def pictures(L): 
    f='/home/user/AoeLikex/docs/film/intro-mend/gate-whole.mp4'; a,b=min(L),max(L)
    if b-a+1==len(L): yield from ((a+i,x) for i,x in enumerate(G.read(f,a,len(L))))
    else: yield from ((k,next(G.read(f,k,1))) for k in L)
if __name__=='__main__':
    P=Q.HV.read(sys.argv[1])[...,:3]; d=sys.argv[2]; os.makedirs(d,exist_ok=True); L=[]
    for q in sys.argv[3].split(','): a,_,z=q.partition('-'); L+=range(int(a),int(z or a)+1)
    for k,p in pictures(L): cv2.imwrite(d+'/%04d.png'%k,change(p,k,mask(k),P,True))
