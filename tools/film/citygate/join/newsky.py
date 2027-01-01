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
    """p: old picture bgr uint8, A: share of sky 0..1, P: new wide sky.
    Only sky: the new sky itself, plus what else lay before the old one (smoke, haze) where it is more than noise. Edges: the light of the thing there is
    worked out (old light less its share of old sky), held near the light of the same thing right beside, and the new sky is put behind it."""
    if not (A>.03).any(): return p          # no sky in the picture
    uv=Q.rays(k); so,sn=np.maximum(Q.old(k,uv),0).astype(np.float32),np.maximum(Q.sky(P,uv),0).astype(np.float32); y=p[...,::-1].astype(np.float32)/255; out=y.copy(); pure=A>.985; open_=cv2.dilate((cv2.erode(pure.astype(np.uint8),np.ones((2,2),np.uint8))),np.ones((9,9),np.uint8))>0; edge=(cv2.GaussianBlur(A,(0,0),.7)>.03)&~pure&open_;          # glass and lattice without open sky beside them stay as they were
    vs=np.zeros_like(y); vs[pure]=V.fwd(so[pure],k,Q.WB)
    r0=np.where(pure[...,None],y-vs,0); r1=cv2.GaussianBlur(r0,(0,0),.9)/(cv2.GaussianBlur(pure.astype(np.float32),(0,0),.9)[...,None]+1e-4); K5=np.ones((5,5),np.uint8); tol=((cv2.dilate(vs,K5)-cv2.erode(vs,K5)).max(-1)*255*(cv2.erode(pure.astype(np.uint8),K5)>0))          # at the outlines of the old clouds a shift of half a point is no smoke
    keep=np.clip((np.abs(r1).max(-1)*255-45-tol)/12,0,1); keep=cv2.morphologyEx(keep,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))[...,None]          # a lamp or a glowing window before the sky: stays as it was
    r=r0; far_=cv2.erode(pure.astype(np.uint8),np.ones((11,11),np.uint8)).astype(np.float32); w=cv2.GaussianBlur(far_,(0,0),3.)[...,None]; r=cv2.GaussianBlur(r*far_[...,None],(0,0),3.)/np.maximum(w,.02);          # smoke is looked for only away from edges, and carried on to them
    m=np.abs(r).max(-1,keepdims=True)*255; r=r*np.clip((m-4-.6*cv2.GaussianBlur(tol,(0,0),2)[...,None])/5,0,1); q=V.fwd(sn[pure],k,Q.WB)+r[pure]; out[pure]=q*(1-keep[pure])+y[pure]*keep[pure]
    # edges, in picture colours: every point lies between the colour of the thing beside it and the sky. Where it lies is read from the finished picture, the mask guides
    As=cv2.GaussianBlur(A,(0,0),.7); near=cv2.dilate(edge.astype(np.uint8),np.ones((9,9),np.uint8))>0; solid=(near&(As<=.02)).astype(np.float32); sw=cv2.GaussianBlur(solid,(0,0),1.8)[...,None]; F=(cv2.GaussianBlur(y*solid[...,None],(0,0),1.8)/np.maximum(sw,1e-5))[edge]; kn=sw[...,0][edge]>.004
    o_=V.fwd(so[edge],k,Q.WB); n_=V.fwd(sn[edge],k,Q.WB); q=y[edge]; am=As[edge]; den=((o_-F)**2).sum(1); pr=np.clip(((q-F)*(o_-F)).sum(1)/np.maximum(den,1e-6),0,1); sure=np.clip((den-.02)/.06,0,1)*kn; s=(am+np.clip(pr-am,-.5,.5)*sure)[:,None]; t_=np.clip((am-.03)/.06,0,1)[:,None]; out[edge]=q+s*(n_-o_)*t_
    if stats: print(k,'only sky',int(pure.sum()),'edge',int(edge.sum()),'edge points where picture and mask differ much:',round(float((np.abs(s[:,0]-am)>.25).mean()),3),'something before the sky:',int(((m[...,0]>6)&pure).sum()),flush=True)
    return np.clip(out[...,::-1]*255+.5,0,255).astype(np.uint8)
def mask(k): x=cv2.imread(S+'go/maskf/%04d.png'%k,-1); return 1-x[...,3].astype(np.float32)/65535
def pictures(L): 
    f='/home/user/AoeLikex/docs/film/intro-mend/gate-whole.mp4'; a,b=min(L),max(L)
    if b-a+1==len(L): yield from ((a+i,x) for i,x in enumerate(G.read(f,a,len(L))))
    else: yield from ((k,next(G.read(f,k,1))) for k in L)
if __name__=='__main__':
    P=Q.HV.read(sys.argv[1])[...,:3]; d=sys.argv[2]; os.makedirs(d,exist_ok=True); L=[]
    for q in sys.argv[3].split(','): a,_,z=q.partition('-'); L+=range(int(a),int(z or a)+1)
    for k,p in pictures(L): cv2.imwrite(d+'/%04d.png'%k,change(p,k,mask(k),P,True))
